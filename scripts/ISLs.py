import os
import time
from path import Path
import sys
import random
from datetime import datetime,timezone


from snklib.utils import YamlHandler,json2dict,dict2json,intervals_fmt
from snklib.network import sNet
from snklib.link import Availability # for ISL failure model

from entity import ISLs_template,iISLs_template,sISLs_template,document_template
from entity import ISL


def ISLs(cfg_path):
    global positions
    yml = YamlHandler(cfg_path)
    config = yml.read_yaml()
    dump_path = Path(config["dump_path"])
    base_ins_path =  config['base_ins_path']

    # update cfg file
    os.system("cp {} {}".format(cfg_path, dump_path / "config.yaml"))

    print("======= GENERATES ISLs =======")
    t0 = time.perf_counter()

    random.seed(config['random_seed'])


    sce_start_time = datetime.fromisoformat(config['start_time']).replace(tzinfo=timezone.utc)
    sce_end_time = datetime.fromisoformat(config['end_time']).replace(tzinfo=timezone.utc)

    isl_start_time = sce_start_time
    isl_end_time = sce_end_time

    isl_start_stamp = isl_start_time.timestamp()
    isl_end_stamp = isl_end_time.timestamp()
    isl_total_seconds = int(isl_end_stamp - isl_start_stamp)
    # stamps num

    # availability

    '''stage 1. adj build '''

    constellations = config['constellations']
    lump_data = json2dict(dump_path /"lump.json")
    snet = sNet()
    print("\n-> adj mat gen stage...")
    layer_adj_mat={}

    for layer_name,layer in constellations.items():
        if not layer['enable'] or not layer['ISL']['enable']:
            continue

        # layer parameter load
        num_orbit= layer['num_orbits']
        num_sat = layer['num_sats_per_orbit']
        phase_factor = layer['phase_factor']
        layer_idx = layer['layer_idx']

        ISL_args = layer['ISL']
        circuit = ISL_args['circuit']
        motif = ISL_args['motif']
        #get adjacency by topo
        snet.add_layer(
            layer_name=layer_name,
            sat_id_list= lump_data['constellations'][layer_name]['sats']['id_list'],
            num_orbit=num_orbit,
            num_sat=num_sat,
            layer_idx=layer_idx,
            phase_factor=phase_factor,
            motif=motif,
            circuit=circuit
        )

    snet.build_graph()



    '''stage 2. availability cycle'''
    print("\n-> availability gen stage...")

    availability_interval={}
    for layer_name,layer in constellations.items():
        if not layer['enable'] or not layer['ISL']['enable']:
            continue
        ISL_args = layer['ISL']
        iISL_avb_arg = ISL_args['iISL']["availability"]
        sISL_avb_arg  = ISL_args['sISL']["availability"]
        iISL_adj_mat, sISL_adj_mat, adj_mat = snet.layer_adj[layer_name]
        ISL_args.update({
            "isl_start_stamp":isl_start_stamp,
            "isl_end_stamp":isl_end_stamp
        })

        isl_avb_scheme = Availability(**ISL_args,base_ins_path=base_ins_path)
        availability_interval = isl_avb_scheme(iISL_adj_mat=iISL_adj_mat,intervals=availability_interval) #write to intervals
        availability_interval = isl_avb_scheme(sISL_adj_mat=sISL_adj_mat,intervals=availability_interval)

        print("--> layer:{},iISL scheme:{}, sISL scheme:{}".format(layer_name,iISL_avb_arg['scheme'],sISL_avb_arg['scheme']))







    '''cycle 3 czml'''
        # unreliable isl
        # duty ratio available_stamps
    print("\n-> file gen stage...")

    for layer_name, layer in constellations.items():
        if not layer['enable'] or not layer['ISL']['enable']:
            continue
        ISL_args = layer['ISL']

        iISL_rgba = ISL_args['iISL']["rgba"]
        sISL_rgba = ISL_args['sISL']["rgba"]
        iISLs_template["polyline"]["material"]["solidColor"]["color"]["rgba"] = iISL_rgba
        sISLs_template["polyline"]["material"]["solidColor"]["color"]["rgba"] = sISL_rgba

        '''stage3: construct ISLs CZML file without intervals'''
        ISLs_czml_list = []
        ISLs_czml_list.append(document_template)
        ISLs_czml_list.append(ISLs_template)
        ISLs_czml_list.append(iISLs_template)
        ISLs_czml_list.append(sISLs_template)
        ISLs_obj_list=[]

        cnt_iISL=0
        cnt_sISL=0
        for isl_id,intervals in availability_interval.items():
            type,satNumi,satNumj = isl_id.split("-")
            if int(satNumi[0])!=layer['layer_idx'] or int(satNumj[0])!=layer['layer_idx']:
                continue
            name =isl_id
            id = isl_id
            description = isl_id
            ref = ["SAT-{}#position".format(satNumi),"SAT-{}#position".format(satNumj)] #note!

            isl = ISL(name=name,id=id,description=description,ref=ref)
            if satNumi[1:3] != satNumj[1:3]:# not in same orbit
                isl.setLineColor(sISL_rgba)
                isl.setParent('sISLs')
                cnt_sISL+=1
            else:
                isl.setLineColor(iISL_rgba)
                isl.setParent('iISLs')
                cnt_iISL+=1


            isl.setTime(isl_start_time,isl_end_time)
            ISLs_czml_list.append(isl.get_item())
            ISLs_obj_list.append(isl)
        ISLs_obj_list = sorted(ISLs_obj_list,key=lambda x:x.id)

        '''stage 4,load intervals'''

        for isl_obj in ISLs_obj_list:
            this_available_intervals = availability_interval[isl_obj.id]
            isl_obj.intervals_load(this_available_intervals)

        ISLs_obj_list = sorted(ISLs_obj_list, key=lambda x: x.id)

        intervals_fmt(availability_interval)
        isls_lump = {
            "id_list": [item.id for item in ISLs_obj_list],
            "data": availability_interval

        }

        ''' stage 5: ISL save '''
        lump_data["constellations"][layer_name]["isls"]=isls_lump
        print("number of ISLs: intra-plane ISL:{}, inter-plane ISL:{}, total:{}".format(cnt_iISL,cnt_sISL,cnt_iISL+cnt_sISL))

        # data file
        czml_fp = "{}_isls.czml".format(layer_name)
        dict2json(dump_path/czml_fp,ISLs_czml_list)

        # lump file
        dict2json(dump_path/"lump.json",lump_data)

        print("--> CZML: {}/{}".format(dump_path,czml_fp))

    t1 = time.perf_counter()
    print("-> time consumption :{:.2f}".format(t1-t0))




if __name__ == "__main__":
    cfg_path = "../configs/toys/toy1.yaml"

    # cfg_path = '../configs/2409structure/202f00bm2.yaml'
    # cfg_path = '../configs/public/starlink-P1.yaml'
    # cfg_path = '../configs/public/telesat.yaml'
    # cfg_path = '../configs/public/toy2.yaml'
    # cfg_path = '../configs/2411structure/362-53d-bm2.yaml'
    # cfg_path = '../configs/2507structure/363490.yaml'

    # cfg_path = '../configs/public/Starlink.yaml'
    # cfg_path = '../configs/250831structure/OneWeb.yaml'
    # cfg_path = '../configs/250831structure/Starlink.yaml'

    # cfg_path = '../configs/250831structure/Kuiper.yaml'
    # cfg_path = '../configs/250831structure/Starlink-MPO+.yaml'

    # cfg_path = '../configs/250831structure/Starlinkbm1.yaml'
    # cfg_path = '../configs/250831structure/Starlinkb0m1.yaml'

    # cfg_path = '../configs/250831structure/Starlinkm1.yaml'
    # cfg_path = '../configs/250831structure/Starlinkm1Fm10.yaml'


    # cfg_path = '../configs/250831structure/Starlink.yaml'
    # cfg_path = '../configs/250831structure/OneWeb-L5.yaml'
    # cfg_path = '../configs/250831structure/OneWeb-L5-opt.yaml'
    # cfg_path = '../configs/250831structure/OneWeb.yaml'
    # cfg_path = '../configs/250831structure/Telesat-MPO+.yaml'

    # cfg_path = '../configs/250831structure/OneWeb.yaml'


    # cfg_path = '../configs/public/oneweb-P1.yaml'
    # cfg_path = '../configs/public/kuiper.yaml'
    if len(sys.argv) > 2:
        print("Usage: python ISLs.py ./config.yaml")
        sys.exit(1)
    elif len(sys.argv) == 2:
        cfg_path = sys.argv[1]
    ISLs(cfg_path)