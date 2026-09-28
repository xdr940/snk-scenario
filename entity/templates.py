root_template={
    "id":"root",
    "name":"root",
    "parent":None
}
document_template ={
        "id": "document",
        "version": "1.0"
    }
SATs_template = {
        "id":"SATs",
        "name":"SATs",
        "description":"collection of SAT",
        "parent": "root",
        "model": {
            "gltf":"/Libs/3d_models/camSat.glb",
            "scale": 0.1,
            "minimumPixelSize": 64,
            "runAnimations": False,
            "show":False
        }


}


TFCs_template = {
    "id": "TFCs",
    "name": "TFCs",
    "description": "collection of traffics",
    "parent": "root",
    "polyline": {
        "width": 2,
        "material": {
            "solidColor": {
                "color": {
                    "rgba": [
                        123,
                        22,
                        0,
                        150
                    ]
                }
            }
        },

    }
}

ISLs_template = {
        "id":"ISLs",
        "name":"ISLs",
        "description":"collection of ISL",
        "parent":"root"
      }

sISLs_template = {
    "id": "sISLs",
    "name": "sISLs",
    "description": "collection of sISLs",
    "parent": "ISLs",
    "polyline": {
        "width": 2,
        "material": {
            "solidColor": {
                "color": {
                    "rgba": [
                        0,
                        255,
                        0,
                        150
                    ]
                }
            }
        },

    }

}
iISLs_template={
    "parent": "ISLs",
    "id": "iISLs",
    "name": "iISLs",
    "description": "collection of iISLs",
    "polyline":{
        "width": 2,
        "material": {
            "solidColor": {
                "color": {
                    "rgba": [
                        0,
                        255,
                        0,
                        150
                    ]
                }
            }
        },

    }
}

eISLs_template = {
        "id":"eISLs",
        "name":"eISLs",
        "description":"collection of eISLs",
        "parent": "root"

}

GSes_template = {
        "id":"GSes",
        "name":"GSes",
        "description":"collection of GSes",
        "parent": "root",
        "model": {
            "gltf":"/Libs/3d_models/building1.glb",
            "scale": 0.1,
            "minimumPixelSize": 64,
            "runAnimations": False,
            "show":False
        }
}
# define 3 types of GS
Ships_template = {
        "id":"Ships",
        "name":"Ships",
        "description":"collection of Ships",
        "parent": "GSes",
        "model": {
            "gltf":"/Libs/3d_models/ship.gltf",
            "scale": 0.1,
            "minimumPixelSize": 64,
            "runAnimations": False,
            "show":False
        }
}
Vehicles_template = {
        "id":"Vehicles",
        "name":"Vehicles",
        "description":"collection of Vehicles",
        "parent": "GSes",
        "model": {
            "gltf":"/Libs/3d_models/launcher_base.glb",
            "scale": 0.5,
            "minimumPixelSize": 64,
            "runAnimations": False,
            "show":False
        }
}
Buildings_template = {
        "id":"Buildings",
        "name":"Buildings",
        "description":"collection of Buildings",
        "parent": "GSes",
        "model": {
            "gltf":"/Libs/3d_models/gs.glb",
            "scale": 0.5,
            "minimumPixelSize": 64,
            "runAnimations": False,
            "show":False
        }
}


GSLs_template = {
        "id":"GSLs",
        "name":"GSLs",
        "description":"collection of GSs",
        "parent": "root"

}

MSes_template = {
        "id":"MSes",
        "name":"MSes",
        "description":"collection of MS",
        "parent":"root"
      }

mSats_template = {
        "id":"mSats",
        "name":"mSats",
        "description":"collection of MS Sats",
        "parent": "MSes",
        "model": {
            "gltf":"/Libs/3d_models/camSat.glb",
            "scale": 0.5,
            "minimumPixelSize": 64,
            "runAnimations": False,
            "show":False
        }
}
mAcfs_template = {
        "id":"mAcfs",
        "name":"mAcfs",
        "description":"collection of Aircrafts",
        "parent": "MSes",
        "model": {
            "gltf":"/Libs/3d_models/missile.glb",
            "scale": 0.5,
            "minimumPixelSize": 64,
            "runAnimations": False,
            "show":False
        }
}


MSLs_template = {
        "id":"MSLs",
        "name":"MSLs",
        "description":"collection of MSLs",
        "parent": "root"

}