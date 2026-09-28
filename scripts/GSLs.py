import os
from path import Path
import time
from datetime import datetime,timezone
import numpy as np


import sys

from snklib.utils import json2dict,dict2json
from snklib.link import access_rule_factory
from snklib.link import Accessv4 as Access

from snklib.utils import YamlHandler
from snklib.utils import Id2numId,calculate_coverage
from snklib.satgen import get_real_entities

from entity import document_template,GSLs_template
from entity import GSL










def GSLs(cfg_path):
    global task_over_cnt
    t1 = time.perf_counter()

    yml = YamlHandler(cfg_path)
    config = yml.read_yaml()
    dump_path = Path(config["dump_path"])
    # update cfg file
    os.system("cp {} {}".format(cfg_path, dump_path / "config.yaml"))

    GSes_path = dump_path/"gses.czml"

    multi_threading = config['multi_threading']

    sce_start_time = datetime.fromisoformat(config['start_time']).replace(tzinfo=timezone.utc)
    sce_end_time = datetime.fromisoformat(config['end_time']).replace(tzinfo=timezone.utc)
    sce_start_stamp = sce_start_time.timestamp()
    time_step = config['time_step']
    lump_data = json2dict(dump_path /"lump.json")



    total_entities = json2dict(GSes_path)
    gses_czml=[]
    gses_czml += get_real_entities(entities=total_entities,parent='Buildings')
    gses_czml += get_real_entities(entities=total_entities,parent='Ships')
    gses_czml += get_real_entities(entities=total_entities,parent='Vehicles')
    layer_gsl_gses={}
    cnt_wo_gsl=0
    cnt_with_gsl=0
    # for layer_name,layer in config['constellations'].items():
        # layer_gsl_gses[layer_name] = []
        # for gs in gses:
        #    if 'gsl' in gs.keys() and 'layer' in gs['gsl'].keys() and layer_name in gs['gsl']['layer']:
        #        layer_gsl_gses[layer_name].append(gs)
        #        cnt_with_gsl+=1
        #    else:
        #        cnt_wo_gsl+=1
    print("\nGENERATING GSLs...# of gses with gsls:{}, wo gsls:{}".format(cnt_with_gsl,cnt_wo_gsl))
    for layer_name,layer in config['constellations'].items():
        if not layer['enable'] or not layer['GSL']['enable']:
            continue
        print("-> ==={}===".format(layer_name))
        if layer['GSL']['enable']==False:
            continue

        layer_idx = layer['layer_idx']
        layer_altitude = layer['seed_satellite']['altitude']
        layer_sat_elevation = layer['sensor']['elevation']
        SATs_path = dump_path/"{}_sats.czml".format(layer_name)

        layer_steering_angle,_,_,access_range = calculate_coverage(altitude=layer_altitude/1e3,elevation=layer_sat_elevation)
        access_range*=1e3*0.9
        """ GSL access stamp to intervals """
        if layer['GSL']['start_time']=='default':
            gsl_start_time = sce_start_time
        else:gsl_start_time = datetime.fromisoformat(layer['GSL']['start_time']).replace(tzinfo=timezone.utc)

        if layer['GSL']['end_time']=='default':
            gsl_end_time = sce_end_time
        else:gsl_end_time = datetime.fromisoformat(layer['GSL']['end_time']).replace(tzinfo=timezone.utc)


        access_rule = access_rule_factory(layer_name = layer_name,layer_idx=layer_idx,gses=gses_czml,access_mode='gsl')



        sats_czml = json2dict(SATs_path)
        sats_czml = get_real_entities(entities=sats_czml,parent='SATs')



        print("--> sats:{}, gses:{}".format(len(sats_czml),len(gses_czml)))

        print("--> access stamps calculating...")


        acc = Access(
            src_start_time=sce_start_time,
            src_end_time=sce_end_time,
            tgt_start_time=gsl_start_time,
            tgt_end_time=gsl_end_time,
            time_step=time_step
        )
        acc.load_srcNodes(srcs_czml=sats_czml,mode='sat')
        acc.load_tgtNodes(tgts_czml=gses_czml,mode='gs')

        access_stamps = acc.calculation_gsl(access_rule=access_rule,access_range=access_range)

        acc.prt_time_consuming()



        GSLs=[]
        GSLs.append(document_template)
        GSLs.append(GSLs_template)


        filtered_access_stamps={}
        for k,v in access_stamps.items():
            gs_id,sat_id = k
            ref = ["{}#position".format(gs_id), "{}#position".format(sat_id)]
            gsl_id = "GSL-{}-{}".format(Id2numId(gs_id),Id2numId((sat_id)))
            gsl = GSL(id =gsl_id,description=gsl_id,ref=ref)
            gsl.set_rgba(layer['GSL']['rgba'])
            pre_time_stamp = sce_start_stamp

            filtered_access_stamp = []
            # v=v.tolist()
            for start,end in v:
                pre_time = datetime.fromtimestamp(pre_time_stamp,tz=timezone.utc)

                this_gsl_start_time = datetime.fromtimestamp(sce_start_stamp+start,tz=timezone.utc)
                this_gsl_end_time = datetime.fromtimestamp(sce_start_stamp+end,tz=timezone.utc)


                inteval = "{}/{}".format(pre_time.isoformat(),this_gsl_start_time.isoformat())
                gsl.add_interval(inteval,False)

                inteval = "{}/{}".format(this_gsl_start_time.isoformat(),this_gsl_end_time.isoformat())
                gsl.add_interval(inteval,True)

                pre_time_stamp = this_gsl_end_time.timestamp()
                filtered_access_stamp.append(v)
            if len(filtered_access_stamp):
                filtered_access_stamps[k] = np.concatenate(filtered_access_stamp,0)
            # add last false
            start_time = datetime.fromtimestamp(pre_time_stamp,tz=timezone.utc)
            inteval = "{}/{}".format(start_time.isoformat(), sce_end_time.isoformat())
            gsl.add_interval(inteval, False)


            GSLs.append(gsl.get_item())
        """conclusion"""
        print("--> total {} visible arc segment".format(len(filtered_access_stamps)))

        gsls_id_list=[]
        for k,v in access_stamps.items():
            gs_numId = k[0].split('-')[-1]
            sat_numId = k[1].split('-')[-1]
            gsls_id_list.append(
                "GSL-{}-{}".format(gs_numId,sat_numId)
            )


        gsls_lump = {
            "id_list": gsls_id_list,
            "data": None
        }
        lump_data["constellations"][layer_name].setdefault("gsls",gsls_lump)
        dict2json(dump_path/"lump.json",lump_data)


        gsl_dump_file = "{}_gsls.czml".format(layer_name)
        dict2json(dump_path / gsl_dump_file, GSLs)



        print("--> save at {}/{}".format(dump_path, gsl_dump_file))

    t2 = time.perf_counter()
    print("-> scripts time consuming:{:.2f} sec".format(t2-t1))








if __name__ == "__main__":

    cfg_path = '../configs/toys/toy1.yaml'

    if len(sys.argv) > 2:
        print("Usage: python GSLs.py ./config.yaml")
        sys.exit(1)
    elif len(sys.argv) == 2:
        cfg_path = sys.argv[1]
    GSLs(cfg_path)