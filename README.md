# AEBus 2 MQTT

**DISCLAIMER: This linux service is used to translate Discover AEBus CAN messages into readable JSON and publish the data to MQTT.
This software is in no way affiliated with Discover Energy Systems. The software comes with no warrantees or guarantees. Use at your own risk.**

Discover Energy Systems uses a partially propritary protocol for communication between batteries, their Lync gateway(s), and possibly other devices.  The [AEBus Technical Reference Manual](https://discoverenergysys.com/s4x_files/resources/800-0013-aebus-protocol-technical-manual.pdf) can be downloaded from the Discover Energy System website.


## Software Status
This software currently handles the following AEBus PGNs:
- 0x01F006 (Battery Stats Reduced)
- 0x01F007 (Fault Status Reduced)

The software was installed and tested on a Raspberry-PI with isolated CAN hat. The CAN hat is wired to the Lync (AEBus) network via a modified CAT6 cable.

Tested batteries:
- Original Helios (rubber feet and display)

## Installing

This application can be installed as a systemd service. Distribution tarballs can be found in the ./dist directory. The tarballs contained
built output from PyInstaller, a aebus2mqtt.service file, a aebus2mqtt.ini file, and an install.sh shell script to install.

The installer script assumes the following:

1. Systemd configuration path at /etc/systemd/system
2. systemctl available at the command line

Download the distribution for your platform and run the install script.

```bash
$ wget https://github.com/djoly/aebus2mqtt/raw/main/dist/aebus2mqtt_x86_64.tgz
$ tar -xzf aebus2mqtt_x86_64.tgz
$ cd aebus2mqtt_x86_64
$ sudo ./install.sh
```

The installer script will copy the python app and dependencies to /usr/local/bin/aebus2mqtt.
The aebus2mqtt.service file will be copied to /etc/systemd/system/aebus2mqtt.service.
The aebus2mqtt.ini file will be copied to /etc/aebus2mqtt.ini.

Configuration changes can be made to the ini config file.

The installer will enable the aebus2mqtt.service, but it will not start the service. Before starting the service, make sure
the CAN interface is up.

You can run the following command to create a can0 interface, assuming socketcan compatible hardware is used.

```bash
$ sudo ip link set can0 up type can bitrate 250000 restart-ms 100
```

Alternately, you can use the networkd service to manage the can interface.

First, add the can0 interface to the network configuration.

```ini
# /etc/systemd/network/80-can0.network
[Match]
Name=can0

[CAN]
BitRate=250K
RestartSec=100ms
```

If the network service is not running, enable and start it:

```bash
$ sudo systemctl enable systemd-networkd
$ sudo systemctl start systemd-networkd
```

If it's already running, restart the service:

```bash
$ sudo systemctl restart systemd-networkd
```

Verify the can0 interface is up:

```bash
$ ifconfig
```

You should see a can0 interface:

```bash
can0: flags=193<UP,RUNNING,NOARP>  mtu 16
unspec 00-00-00-00-00-00-00-00-00-00-00-00-00-00-00-00  txqueuelen 10  (UNSPEC)
RX packets 0  bytes 0 (0.0 B)
RX errors 0  dropped 0  overruns 0  frame 0
TX packets 0  bytes 0 (0.0 B)
TX errors 0  dropped 0 overruns 0  carrier 0  collisions 0
```

Use candump to verify the CAN messages are being received:

```bash
$ candump can0
```

You should see AEBus messages dumped to the console. It is not necessary to leave candump running for this service to work. As long as the can network interface remains up, the CAN messages will be received.

Make sure you have the mosquitto MQTT server reachable, and you should be all set to start publishing battery data.

## Development and Testing

### Suggested setup

Testing and development is easier with good tooling. Socketcan and can-tools are freely available on Linux. Installing can-tools provides candump, canplayer, and cansniffer utilities to aid in development and testing.

1. Linux computer/server 
2. can-tools installed
3. CAN hardware natively supported by socketcan

To dump real CAN messages, establish a can interface:

```bash
$ sudo ip link set can0 up type can bitrate 250000 restart-ms 100
```

Then use candump to dump the CAN messages to a log file:

```bash
$ candump -L can0 > messages.log
```

These messages can then be replayed to a virtual can channel (e.g. vcan0) on a separate machine with no CAN hardware.

```bash
$ sudo modprobe vcan
$ sudo ip link add dev vcan0 type vcan
$ sudo ip link set vcan0 up
$ canplayer -l i -I messages.log vcan0=can0
```

Run the command line script:

```bash
$ python3 main.py
```

Use mosquitto_sub to receive published battery data.

```bash
$ mosquitto_sub -h localhost -p 1883 -t eflexbatteries
```

### Regex to generate python-can Message objects from candump logs

Unit tests can be written for each handler using real CAN messages from candump. A regex search and replace in a supporting editor can be used to quickly create python-can Message objects. For example:

Search for:

```
\((\d{10}\.\d{6})\)\scan0\s(?<id>[0-9A-Z]{8})#(?<b1>[0-9A-Z]{2})(?<b2>[0-9A-Z]{2})(?<b3>[0-9A-Z]{2})(?<b4>[0-9A-Z]{2})(?<b5>[0-9A-Z]{2})(?<b6>[0-9A-Z]{2})(?<b7>[0-9A-Z]{2})(?<b8>[0-9A-Z]{2})
```

Replace with:

```
Message(arbitration_id = 0x\2, timestamp = \1, data = [0x\3,0x\4,0x\5,0x\6,0x\7,0x\8,0x\9,0x\10]),
```

Run unit tests using pytest:

```bash
$ pytest
```

### Adding support for additional PGNs

This software uses a message router and message handlers. Each PGN gets its own message handler, and will extend either J1939MessageHandler or N2KMessageHandler. Message Handlers must implement three methods:

- _get_pgn: Returns the PGN of the message to be handled. If the router receives a message with the specified PGN, the received message will be passed to that handler.
- handle_data: Handle the received data.

Message Handlers handling N2K Fast Packet messages and extending N2KMessageHandler will receive data from multiple messages. The data is aggregated by the N2KMessageHandler, and passed to the handle_data method once all databytes have been received.

### Running builds
Build scripts can be found in the scripts folder. Build scripts use docker to run the build in an isolated environment, using PyInstaller. When running builds targeted for another architecure than the machine running the build, use the qemu emulator:

```bash
$ sudo apt-get install qemu binfmt-support qemu-user-static
$ docker run --rm --privileged multiarch/qemu-user-static --reset -p yes
```

Run the build script(s) from the root project directory.

```bash
$ ./scripts/build_aarch64.sh
$ ./scripts/build_x86_64.sh
```

## References and Links

### Documentation

- [Python struct](https://docs.python.org/3/library/struct.html)
- [Python-Can](https://python-can.readthedocs.io/en/stable/index.html)
- [AEBus Technical Reference Manual](https://discoverenergysys.com/s4x_files/resources/800-0013-aebus-protocol-technical-manual.pdf)
- [J1939 Tutorial](https://www.csselectronics.com/pages/j1939-explained-simple-intro-tutorial)
- [J1939 29-bit extended CAN frame identifer](https://www.csselectronics.com/cdn/shop/files/j1939-pgn-18-bit-extended-can-identifier-pdu.svg)

### Socketcan Utils and hardware

- [Socketcan compatible hardware](https://elinux.org/CAN_Bus)
- [CAN Utils elinux](http://elinux.org/CAN_Bus)
- [CAN Utils Git](https://github.com/linux-can/can-utils)
- [Waveshare 2-Channel Isolated CAN HAT for Raspberry Pi](https://www.waveshare.com/product/raspberry-pi/hats/2-ch-can-hat.htm)
- [Innomaker USB CAN Analyzer](https://www.inno-maker.com/product/usb2can-cable/)
