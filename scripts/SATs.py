import sys
import os
from datetime import datetime
from path import Path
import json
import time

from snklib.satgen import generate_tles_from_scratch_with_sgp,generate_tles_from_scratch_manual,generate_tles_from_tle_seed
from snklib.satgen import SatelliteCzml
from snklib.utils import json2dict,dict2json,readtles,calculate_coverage,YamlHandler
from snklib.utils.formatter import altitude2period

from entity import SATs_template,root_template


def SATs(cfg_path):
    yml = YamlHandler(cfg_path)
    config = yml.read_yaml()
    dump_path = Path(config["dump_path"])
    os.system("cp {} {}".format(cfg_path, dump_path / "config.yaml"))


    print("\nGENERATING CONSTELLATION...")
    t1 = time.perf_counter()
    print("-> sce duration:{} -> {}".format(config['start_time'],config['end_time']))
    print("-> time step: {} s".format(config['time_step']))

    constellations = config['constellations']

    for layer_name,layer in constellations.items():
        if not layer['enable']:
            continue

        print("-> ==={}===".format(layer_name))
        tle_file_path = dump_path/(layer_name+"_tle.txt")
        altitude=None
    # phase_factor = constellation['phase_factor']
    # perigee_degree = constellation['perigee_degree']
    # orbit_shift= phase_factor*360/constellation['num_orbits']/constellation['num_sats_per_orbit']
        if'seed_satellite' in layer.keys() and  layer['seed_satellite']:
            altitude = layer['seed_satellite'].get('altitude', None)
            if altitude:
                layer['seed_satellite']['mean_motion_rev_per_day'] = altitude2period(altitude)
            generate_tles_from_scratch_manual(
                filename_out=tle_file_path,
                constellation_name=layer_name,
                layer_idx=layer['layer_idx'],
                num_orbits=layer['num_orbits'],
                num_sats_per_orbit=layer['num_sats_per_orbit'],
                phase_factor=layer['phase_factor'],
                raan_increment =layer['raan_increment'],
                seed_satellite=layer['seed_satellite']
            )
        elif 'sgp' in layer.keys() and layer['sgp']:
            altitude = layer['sgp'].get('altitude',None)
            if altitude:
                mean_motion_rev_per_day = altitude2period(altitude)
            else:
                mean_motion_rev_per_day = layer['sgp'].get('mean_motion_rev_per_day', None)

            generate_tles_from_scratch_with_sgp(
                filename_out=tle_file_path,
                constellation_name=layer_name,

                num_orbits=layer['num_orbits'],
                num_sats_per_orbit=layer['num_sats_per_orbit'],

                phase_diff=layer['sgp']['phase_diff'],
                inclination_degree =  layer['sgp']['inclination_degree'],
                eccentricity = layer['sgp']['eccentricity'],
                arg_of_perigee_degree = layer['sgp']['perigee_degree'],
                mean_motion_rev_per_day = mean_motion_rev_per_day
            )
        elif 'seed_tle' in layer.keys() and layer['seed_tle']:
            #expired
            generate_tles_from_tle_seed(
                filename_out=tle_file_path,
                constellation_name=layer_name,
                layer_idx=layer['layer_idx'],
                num_orbits=layer['num_orbits'],
                num_sats_per_orbit=layer['num_sats_per_orbit'],
                phase_factor=layer['phase_factor']
            )


        # load tles file
        lines = readtles(tle_file_path)
        if  layer.get('rgb',False):color_list=  [layer['rgb']]*layer['num_orbits']*layer['num_sats_per_orbit']
        else:color_list=None
        container = SatelliteCzml(
            tle_list=lines,
            color_list=color_list,
            start_time= datetime.fromisoformat(config['start_time']),
            end_time=datetime.fromisoformat(config['end_time']),
            orb_num=layer['num_orbits'],
            sat_num=layer['num_sats_per_orbit'],
            time_step=config['time_step']
        )






        SATs_czml_list =json.loads(container.get_czml())

        id_list =[]
        for item in SATs_czml_list:
            if item["id"]!="document":
                item["parent"] = SATs_template["id"]

                if 'sat_model' in layer.keys():
                    item.setdefault('model',SATs_template['model'])
                    item['model']['gltf'] = layer['sat_model']['gltf']


                id_list.append(item['id'])
            else:
                item["parent"] = None
        SATs_czml_list.insert(1,root_template)
        SATs_czml_list.insert(2,SATs_template)

        id_list.sort()

        sat_lump = {
            "id_list": id_list,
            "data": []
        }
        sensor_lump = {}
        sensor_lump.update(layer['sensor'])
        steering_angle,r_arc,r_chord,access_range = calculate_coverage(elevation=layer['sensor']['elevation'],altitude=altitude/1e3)
        sensor_lump.update({
            "steering_angle": int(steering_angle),
            "radius":int(r_chord*1e3),
            "r_arc":int(r_arc*1e3)
        })
        ''' stage5 save '''
        if 'seed_satellite' in layer:
            inclination = layer['seed_satellite']['inclination_degree']
        elif 'sgp' in layer:
            inclination = layer['sgp']['inclination_degree']
        else:inclination=None

        lump_data = json2dict(dump_path/"lump.json")
        lump_data['constellations'][layer_name].setdefault("sats",sat_lump)
        lump_data['constellations'][layer_name].setdefault("sensor",sensor_lump)

        print("--> constellation args: \t (N_p, M_p, F,i)  = ({},{},{},{})".format(
            layer['num_orbits'],
            layer['num_sats_per_orbit'],
            layer['phase_factor'],
            inclination
        ))

        czml_fp = dump_path/"{}_sats.czml".format(layer_name)
        dict2json(czml_fp,SATs_czml_list)

        dict2json(dump_path/"lump.json",lump_data)



        print("--> CZML: {}".format(czml_fp))
        t2 = time.perf_counter()
        print("--> CONSTELLATION construction finish ({:.2f})".format(t2 -t1))



if __name__ == "__main__":
    cfg_path = "../configs/toys/toy3.yaml"
    if len(sys.argv) >2:
        print("Usage: python SATs.py ./config.yaml")
        sys.exit(1)
    elif len(sys.argv)==2:
        cfg_path = sys.argv[1]

    SATs(cfg_path=cfg_path)