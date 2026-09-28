from datetime import datetime,timezone
import numpy as np
import pymap3d as pm

from snklib.satgen import SatelliteCzml,get_real_entities
from snklib.utils import lalong_str2num

from .templates import *


class BasicEntity():
    def __init__(self):
        self.template={}

    def __getattr__(self, item):
        if item in self.template.keys():
            return self.template[item]


    def get_item(self):
        return self.template

    def setTime(self, start_time, end_time):
        interval = start_time.isoformat() + "/" + end_time.isoformat()

        self.template["availability"] = [interval]
        self.template["polyline"]["show"][0]["interval"] = interval
        self.start_time = start_time
        self.start_stamp = start_time.timestamp()

        self.end_time = end_time
        self.end_stamp = end_time.timestamp()

    def setLabel(self,text):
        self.template['label']['text'] = text
    def setParent(self,parent):
        self.template["parent"] = parent
class xSL(BasicEntity):
    def __init__(self):
        super().__init__()

    def setLineColor(self,rgba=[128,128,128,150]):
        if self.__class__.__name__ in ['ISL']:
            self.template["polyline"]["material"]["solidColor"]["color"]["rgba"] = rgba #ISL
        if self.__class__.__name__ in ['eISL','GSL','MSL']:
            self.template["polyline"]["material"]["polylineDash"]["color"]["rgba"] = rgba# GSL,eISL,MSL


            # self.template["polyline"]["material"]["solidColor"] = {}
            # self.template["polyline"]["material"]["solidColor"]["color"] = {}
            # self.template["polyline"]["material"]["solidColor"]["color"]["rgba"] = rgba
            # self.template["polyline"]["width"] = 1

            # self.template["polyline"]["material"]["polylineGlow"]["color"]["rgba"] = rgba

    def add_interval(self, str, tf=True):
        self.template['polyline']['show'].append(
            {
                "interval": str,
                "boolean": tf
            }
        )




    def intervals_load(self,stamp_intervals):
        '''
        |------------111111111111------------|
        |           |           |           |
        pre_time    |           |           |
                    |           |           |
            duration_start  duration_end    |
                                pre_time    |
                                          post_time

        :param stamp_intervals: 已经没有超时的了
        :return:
        '''
        ret_intervals=[]
        intervals_update = []
        self.template["polyline"]["show"] = intervals_update

        if not len(stamp_intervals):
            inteval = "{}/{}".format(self.start_time.isoformat(), self.end_time.isoformat())
            intervals_update.append({
                "interval": inteval,
                "boolean": False
            })

            # return ret_intervals
            return []


        pre_time = self.start_time



        for start, end in stamp_intervals:
            if end<start:
                pass

            duration_start_time = datetime.fromtimestamp(self.start_stamp + start, tz=timezone.utc)
            duration_end_time = datetime.fromtimestamp(self.start_stamp + end, tz=timezone.utc)


            #pre false interval
            pre_false_inteval = "{}/{}".format(pre_time.isoformat(), duration_start_time.isoformat())
            intervals_update.append({
                "interval": pre_false_inteval,
                "boolean": False
            })


            # current true interval
            this_inteval = "{}/{}".format(duration_start_time.isoformat(), duration_end_time.isoformat())
            intervals_update.append(
                {
                    "interval": this_inteval,
                    "boolean": True
                }
            )
            ret_intervals.append([start, end])
            pre_time = duration_end_time



        post_inteval = "{}/{}".format(pre_time.isoformat(), self.end_time.isoformat())
        intervals_update.append({
            "interval": post_inteval,
            "boolean": False
        })


        return ret_intervals
    def get_num_intervals(self):
        return len( self.template['polyline']['show'])
class ISL(xSL):
    def __init__(self,id,name,description,ref):
        super().__init__()

        self.template = {
        "id":"none",
        "name":"none",
        "parent":"iISLs",
        "availability":None,
        "description":None,
        "polyline":{
          "show":[

            {
              "interval":None,
              "boolean":True
            }

          ],
          "width":2,
          "material":{
              # "polylineGlow": {
              #     " glowPower": 0.2,
              #     "taperPower": 1,
              #     "color": {
              #         "rgba": [
              #             0,
              #             255,
              #             255,
              #             255
              #         ]
              #     }
              # },
              "solidColor":{
                  "color":{
                      "rgba": [
                          0,
                          0,
                          255,
                          150
                      ]
                  }
              }
          },
          "arcType":"NONE",
          "positions":{
            "references":[
              "none","none"
            ]
          }
        }
      }

        self.template["id"] = id
        self.template["name"] = name
        self.template["description"] = description
        self.template["polyline"]["positions"]["references"] = ref


class eISL(xSL):
    def __init__(self,id=None,description=None,name=None,ref=None):
        super().__init__()
        self.template = {
            "id": "none",
            "name": "none",
            "parent": "eISLs",
            "availability": [],
            "description": None,
            "polyline": {
                "show": [
                    {
                        "interval": None,
                        "boolean": True
                    }
                ],
                "width": 3,
                "material": {
                    "polylineDash": {
                        "color": {
                            "rgba": [
                                0,
                                0,
                                0,
                                255
                            ]
                        },
                        "gapColor":{
                            "rgba":[
                                255,
                                255,
                                255,
                                255
                            ]
                        }
                    }
                },

                "arcType": "NONE",

                "positions": {
                    "references": [
                        None,
                        None

                    ]
                }
            }
        }
        self.template['id']=id
        self.template['name'] = name
        self.template['description']=description
        self.template["polyline"]["positions"]["references"] = ref



# class GSL(xSL):
#     def __init__(self):
#         super().__init__()



class GSL:
    def __init__(self,id=None,description=None,ref=None):
        self.template = {
            "id": "none",
            "name": "none",
            "parent": "GSLs",
            "availability": [],
            "description": None,
            "polyline": {
                "show": [
                    {
                        "interval": None,
                        "boolean": True
                    }
                ],
                "width": 2,
                "material": {
                    "polylineDash": {
                        "color": {
                            "rgba": [
                                0,
                                0,
                                255,
                                255
                            ]
                        },
                        "gapColor":{
                            "rgba":[
                                255,
                                255,
                                255,
                                255
                            ]
                        }
                    }
                },
                "arcType": "NONE",
                "positions": {
                    "references": [
                        None,
                        None

                    ]
                }
            }
        }
        self.template['polyline']['show']=[]
        self.template['id']=id
        self.template['description']=description
        self.template["polyline"]["positions"]["references"] = ref

    def add_interval(self,str,tf=True):
        self.template['polyline']['show'].append(
            {
                "interval": str,
                "boolean":tf
            }
        )
    def set_rgba(self,rgba):
        self.template['polyline']['material']['polylineDash']['color']['rgba']=rgba
    def get_item(self):
        return self.template
    def add_availability(self,interval):
        self.template['availability'].append(interval)


class Station(BasicEntity):
    def __init__(self):
        super().__init__()

    def setPos(self,cartesian):
        self.template['position']['cartesian'] = cartesian


class GroundStation(Station):
    def __init__(self,id,name,description,GS_Type):
        super().__init__()

        self.template = {
            "id": None,
            "name": None,
            "parent":"GSes",
            "availability": None,
            "description": None,
            "model": {
                "gltf": "/Libs/3d_models/gs.glb",
                "scale": 0.5,
                "minimumPixelSize": 64,
                "runAnimations": False,
                "show": False
            },
            "label": {
                "fillColor": {
                    "rgba": [
                        0, 255, 255, 255
                    ]
                },
                "font": "15pt Lucida Console",
                "horizontalOrigin": "LEFT",
                "outlineColor": {
                    "rgba": [
                        0, 0, 0, 255
                    ]
                },
                "outlineWidth": 2,
                "pixelOffset": {
                    "cartesian2": [
                        12, 0
                    ]
                },
                "show": True,
                "style": "FILL_AND_OUTLINE",
                "text": "AGI",
                "verticalOrigin": "CENTER"
            },
            "position":{
                "cartesian": None,
                # "referenceFrame": "INERTIAL"
            }
            ,
            "cylinder":{
                "length": 400000.0,
                "topRadius": 0.0,
                "bottomRadius": 100000.0,
                "material": {

                    "solidColor": {
                        "color": {
                            "rgba": [255, 0, 0, 255],
                        },

                    }
                }
            }

        }

        self.template["id"] = id
        self.template["name"] = name
        self.template["description"] = description
        self.template['parent'] = GS_Type

        if GS_Type in ['Buildings']:
            self.template['model'] = Buildings_template['model']
        elif GS_Type in ['Ships']:
            self.template['model'] = Ships_template['model']
        elif GS_Type in ['Vehicles']:
            self.template['model'] = Vehicles_template['model']






    def set_attr(self,attr,data):
        self.template[attr] = data



class MobileStation(Station):


    def __init__(self,*args,**kwargs):
        super().__init__()
        self.template =None
        self.start_time = datetime.fromisoformat(kwargs['start_time']).replace(tzinfo=timezone.utc)
        self.end_time = datetime.fromisoformat(kwargs['end_time']).replace(tzinfo=timezone.utc)

        if "type" in list(kwargs.keys()) and kwargs['type'] == "mSats":
            container = SatelliteCzml(
                tle_list=[kwargs['tle']],
                name_list=[kwargs['name']],
                start_time=self.start_time,
                end_time=self.end_time,
                color_list=[kwargs['rgba']],
                time_step=kwargs['time_step'],
                referenceFrame='FIXED'

            )
            self.template = container.get_json()[0]
            if "model" not in (kwargs.keys()):
                self.template['model'] = mSats_template['model']
                self.template['model']['show']=True
            else:
                self.template['model'] = kwargs['model']

        elif "type" in list(kwargs.keys()) and kwargs['type'] == "mAcfs":
            self.template = {
                "id": "null",
                "description": "null",
                # "availability": "2000-01-01T00:00:00+00:00/2000-01-02T00:00:00+00:00",
                "position": {
                    "epoch": None,
                    "cartesian": [],
                    "interpolationAlgorithm": "LAGRANGE",
                    "interpolationDegree": 20,
                    "referenceFrame": "FIXED"
                },
                "label": {
                    "show": True,
                    "text": "00000",
                    "horizontalOrigin": "LEFT",
                    "pixelOffset": {
                        "cartesian2": [
                            12,
                            0
                        ]
                    },
                    "fillColor": {
                        "rgba": [
                            255,
                            0,
                            0,
                            255
                        ]
                    },
                    "font": "11pt Lucida Console",
                    "outlineColor": {
                        "rgba": [
                            0,
                            0,
                            0,
                            255
                        ]
                    },
                    "outlineWidth": 2
                },
                "orientation": {
                    "velocityReference": "#position"
                },
                "model": {
                    "gltf": " ",  #
                    "scale": 0.3,
                    "minimumPixelSize": 64,
                    "runAnimations": False
                },
                "path": {
                    "show": [
                        {
                            # "interval": "2000-01-01T00:00:00+00:00/2000-01-02T00:00:00+00:00",
                            "boolean": True
                        }
                    ],
                    "width": 5,
                    "resolution": 120,
                    "material": {
                        "polylineOutline": {
                            "color": {
                                "rgba": [255, 0, 255, 255],
                            },
                            "outlineColor": {
                                "rgba": [0, 255, 255, 255],
                            },
                            "outlineWidth": 5,
                        },
                    },
                },
                "threshold": None  # custom
            }



            duration_sec = (self.end_time - self.start_time).seconds
            time_stamps = np.linspace(start=0, stop=duration_sec, num=len(kwargs['path']))
            time_pose = []
            for longlat, stamp in zip(kwargs['path'], time_stamps):
                latitude, longitude = lalong_str2num(longlat)
                if stamp == 0 or stamp == duration_sec:
                    pos = pm.geodetic2ecef(latitude, longitude, 0)
                else:
                    pos = pm.geodetic2ecef(latitude, longitude, 100000)

                time_pose.append(stamp)
                time_pose.append(pos[0])
                time_pose.append(pos[1])
                time_pose.append(pos[2])
            self.template["position"]["cartesian"] = time_pose

            self.template['position']['epoch'] = self.start_time.isoformat()
            self.template['availability'] = self.start_time.isoformat() + "/" + self.end_time.isoformat()
            self.template['path']['show'][0]['interval'] = self.start_time.isoformat() + "/" + self.end_time.isoformat()

            if "description" in kwargs.keys() and kwargs['description']:
                self.template["description"] = kwargs['description']
            else:
                self.template["description"] = kwargs['path'][0] + ' -> ' + kwargs['path'][-1]

            if "model" not in (kwargs.keys()):
                self.template['model'] = mAcfs_template['model']
                self.template['model']['show']=True

            else:
                self.template['model'] = kwargs['model']

        # for k,v in

        self.template["id"] = kwargs['id']
        self.template["name"] = kwargs['name']

        self.template['label']["text"] = kwargs['id']
        self.template['parent'] = kwargs['type']
        if 'msl' in kwargs:
            self.template['msl'] = kwargs['msl']







class MSL:
    def __init__(self,id=None,description=None,ref=None):
        self.template = {
            "id": "none",
            "name": "none",
            "parent": "MSLs",
            "availability": [],
            "description": None,
            "polyline": {
                "show": [
                    {
                        "interval": None,
                        "boolean": True
                    }
                ],
                "width": 2,
                "material": {
                    "polylineDash": {
                        "color": {
                            "rgba": [
                                255,
                                0,
                                0,
                                255
                            ]
                        },
                        "gapColor": {
                            "rgba": [
                                255,
                                255,
                                255,
                                255
                            ]
                        }

                    }
                },
                "arcType": "NONE",
                "positions": {
                    "references": [
                        None,
                        None

                    ]
                }
            }
        }
        self.template['polyline']['show']=[]
        self.template['id']=id
        self.template['description']=description
        self.template["polyline"]["positions"]["references"] = ref

    def add_interval(self,str,tf=True):
        self.template['polyline']['show'].append(
            {
                "interval": str,
                "boolean":tf
            }
        )
    def get_item(self):
        return self.template
    def add_availability(self,interval):
        self.template['availability'].append(interval)




