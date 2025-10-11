#!/bin/bash

# Run this script using sudo, or as root, from this directory to install.
# $ cd <path to this directory>
# $ sudo ./install.sh

UPGRADE=0
if [ -f /etc/systemd/system/aebus2mqtt.service ]; then UPGRADE=1; fi

if [ $(systemctl is-active aebus2mqtt.service) == "active" ]; then
    echo "Stopping existing active aebus2mqtt service...";
    systemctl stop aebus2mqtt.service;
fi

INSTALL_PATH=/usr/local/bin/aebus2mqtt

cp ./aebus2mqtt.service /etc/systemd/system

if [ ! -f /etc/aebus2mqtt.ini ]; then
    echo "Installing config file at /etc/aebus2mqtt.ini...";
    cp ./aebus2mqtt.ini /etc;
else
    echo "Found existing config file at /etc/aebus2mqtt.ini, will not replace.";
fi

if [ -a $INSTALL_PATH ]; then
    echo "Removing existing files at ${INSTALL_PATH}..." 
    rm -rf ${INSTALL_PATH};
fi

echo "Copying files to ${INSTALL_PATH}..."
cp -r ./aebus2mqtt /usr/local/bin/

systemctl enable aebus2mqtt.service

if [ $UPGRADE == 1 ]; then
    echo "Starting aebus2mqtt service...";
    systemctl start aebus2mqtt.service;
else
    echo "Done. Verify the CAN network interface is available and ensure the /etc/aebus2mqtt.ini"
    echo "config file settings are correct. Then run 'sudo systemctl start aebus2mqtt.service'."
fi

