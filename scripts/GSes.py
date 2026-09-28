import sys
from path import Path
import pymap3d as pm

from snklib.utils import dict2json,YamlHandler,json2dict

from entity import GSes_template,Ships_template,Vehicles_template,Buildings_template,document_template
from entity import GroundStation
from entity import gses_lump

def GSes(cfg_path):
    global positions
    yml = YamlHandler(cfg_path)
    config = yml.read_yaml()
    dump_path = Path(config["dump_path"])

    GSes_in = Path(config["root"])/config['gses']['path']

    print("\nGENERATING GSes...")
    print("-> {}".format(dump_path))
    gses_input = json2dict(GSes_in)



    GSes_czml_list=[]
    GSes_czml_list.append(document_template)
    GSes_czml_list.append(GSes_template)
    GSes_czml_list.append(Ships_template)
    GSes_czml_list.append(Vehicles_template)
    GSes_czml_list.append(Buildings_template)

    type_cnt={}
    for GS in gses_input:

        type_cnt.setdefault(GS['type'],0)
        type_cnt[GS['type']]+=1
        if 'gsl' in GS.keys():
            gs_gsl = GS['gsl']
        else:
            gs_gsl=None



        pos = pm.geodetic2ecef(GS['location'][0],GS['location'][1],0)
        gs = GroundStation(
            id = GS['id'],
            name=GS['name'],
            description="Type:{},\nID:{},\nLocation:{}".format( GS['type'],GS['id'],GS['location']),
            GS_Type= GS['type'],

        )
        gs.setParent(GS['type'])
        gs.setPos(list(pos))
        gs.setLabel(GS['name'])
        if(gs_gsl):
            gs.set_attr('gsl',gs_gsl)
        GSes_czml_list.append(gs.get_item())

        gses_lump[GS['type']]["id_list"].append(gs.id)
        gses_lump[GS['type']]["name_list"].append(gs.name)
        gses_lump[GS['type']]["location"].append(GS['location'])



    '''save data '''

    print("-> {} gses,{}".format(len(gses_input),type_cnt))

    czml_fp = dump_path /'gses.czml'
    dict2json(czml_fp, GSes_czml_list)
    print("--> CZML: {}/{}".format(dump_path, czml_fp))


    lump_data = json2dict(dump_path/"lump.json")
    lump_data['gses'] = gses_lump
    dict2json(dump_path / "lump.json", lump_data)




if __name__ == "__main__":
    cfg_path = '../configs/toys/toy1.yaml'
    if len(sys.argv) > 2:
        print("Usage: python GSes.py ./config.yaml")
        sys.exit(1)
    elif len(sys.argv) == 2:
        cfg_path = sys.argv[1]
    GSes(cfg_path)