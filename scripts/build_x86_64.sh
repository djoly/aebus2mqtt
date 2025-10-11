#!/bin/bash
# Run this file from the root project directory.
# $ ./scripts/build_x86_64.sh

set -e -x

distname="aebus2mqtt_x86_64"

# Path where PyInstaller will output application files.
distdir="./dist/x86_64"

docker build -f Dockerfile_x86_64 -t aebus2mqtt_x86_64_builder .

# Run PyInstaller build
docker run --user $(id -u):$(id -g) --rm -it -v "$PWD:/src" aebus2mqtt_x86_64_builder aebus2mqtt.spec --distpath $distdir/$distname --workpath ./build/x86_64 --noconfirm

# Copy additional files to dist directory
cp ./conf/aebus2mqtt.ini.dist $distdir/$distname/aebus2mqtt.ini
cp ./scripts/aebus2mqtt.service $distdir/$distname
cp ./scripts/install.sh $distdir/$distname

# Create dist package
tar -czf ./dist/$distname.tgz -C $distdir .

# Clean up PyInstaller files
rm -rf $distdir

