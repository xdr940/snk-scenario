#!/bin/bash

ROOT_DIR="/home/wxt/aws/snk-scenario-dev/"
export PYTHONPATH="$ROOT_DIR:$PYTHONPATH"


configs=(

"./configs/toys/toy1.yaml"
"./configs/toys/toy2.yaml"
"./configs/toys/toy3.yaml"
"./configs/toys/toy4.yaml"



)
for config_path in  "${configs[@]}";do
	echo "config file:" $config_path

	python  ./scripts_space/INIT.py  $config_path
	python ./scripts_space/SATs.py  $config_path
	python ./scripts_space/ISLs.py  $config_path
	python ./scripts_space/GSes.py  $config_path
	python ./scripts_space/GSLs.py  $config_path


#	python ./scripts_space/MSes.py  $config_path
#	python ./scripts_space/MSLs.py  $config_path
#	python ./scripts_space/geISLs.py  $config_path
#	python ./scripts_space/TFCs.py  $config_path

done







