# Embedded Edge Computing and AI

# Synopsis

The goal of this project was to experiment with machine learning
models on embedded targets as well as create modular and maintainable
code which can serve as a launchpad for future projects and
experiments. A QEMU emulated platform is also supported as a proving
ground for embedded code changes.

# Acknowledgments 

The project was developed by Matt Myers as graduate coursework advised by Professor Seung Woo Son from the University of Massachusetts Lowell.

# Project Evolution

This project was originally proposed as an edge computing 
project that would leverage existing projects such as https://github.com/mlcommons/tiny as a starting point
and develop a method of distributing machine learning workloads
to multiple nodes. However when attempting to get example projects running the following
observations were made:

- The tools for building existing projects were based on end of life proprietary build systems such as (arm mbed).
- relied on a long obsolete versions of tensorflow.
- used high level operating systems such as linux or android.
- lacked documentation for setup.
- did not utilize modern methods such as Docker based build environments.

Therefore the project shifted to building a machine learning edge compute platform with the following characteristics:
- Leverage industry standard free and open source software and build systems.
- Minimize dependencies as far as possible.
- Be simple and easy to port.
- Be testable and easy to develop on.

# Project Tools

## Docker
The project uses a Docker container to set up and abstract the cross compilation environment necessary to build and emulate embedded targets. This allows the build environment and emulation environment to be set up and run within minutes.

## Compilation and Build System
GCC-arm and cmake are used along with the fast make alternative ninja. All of these options are free and open source as well as likely to be supported for decades.

## QEMU and Simulation
QEMU is free and open source software that allows ARM and other processors to be simulated. This allows most of the bugs involving logic, architecture, and memory layout to be solved before the software is loaded onto a real hardware target. Most of the project was developed in emulation and when the time came to add hardware the only work to be done was board support porting.

## Gtest Unit tests
Unit-tests were written with heavy AI assistance with the gtest framework. This was most useful for identifying bugs in parts of the system with complex logic such as those found in the circular buffer and parser.

## Hardware: NUCLEO-F446RE
For hardware deployment the NUCLEO-F446RE was selected which runs the STM32F446RE processor. The STM32F446RE processor runs with 512 Kbytes of flash memory 128 Kbytes of SRAM which is enough flash and ram space to run image classification models.

# Project Challenges
Technical challenges were encountered during this project which lead to weeks of additional debug time. The code examples from the mlcommons/tiny project relied on an older version of tensor-flow lite micro that was originally part of the tensorflow-lite project. The tensorflow code examples though useful required additional porting work specifically surrounding code that initialized the tensorflow operations used by the examples. The website https://netron.app/ was immensely useful for opening the models used in the old examples to examine which tensorflow operations were used in them. When the code did finally run, the tensorflow functions were found to fail silently produce false positive return values.

When the code was running on the QEMU emulator the resulting inferences did not seem to produce results, this was perplexing because the tensorflow functions all produced passing results but the test inferences which were based on the tensorflow "hello world" sine model always produced zeros. First the tensor arena, which serves as a scratch pad was loaded with a test pattern "0xce" to see where the highest extent of the data used by tensor flow reached. The same technique was used to see how much of the C stack was used. The tensor arena and c stack were examined in gdb and found to have plenty of space since the test pattern remained untouched. With memory corruption ruled out (for the most part) tests were run to see if various floating point operations could be completed. Once again, perplexingly, floating point operations executed in the application layer (all functions outside of the tensor flow library) were found to execute correctly. As a one off experiment, the tensorflow library was compiled with a floating point test operation which performed a simple multiplication and printed the result. The result always printed zero. This was the smoking gun for floating point issues. The gnu bin-util tool readelf, which installs with gcc, was used to discover that the fpu flags were mismatched between the application code and tensorflow build see commit 665f6f6. This was resolved by setting both the application code and tensorflow library build to soft floating point and the sine example worked.

When image classification model was proven to work in qemu the project the BSP (board support package) code was split out into its own library to make it easier to port to hardware platforms. Obscure errors and crashes were observed on the BSP conversion branch but not in the original version. The gnu utils nm and readelf were used to discover that gcc was linking in its own versions of syscalls such as __write used by printf. This means that the syscalls defined by the bsp were not being linked in. Perplexingly the syscalls appeared in the bsp library archive file but not in the final elf file. The root was the fact that an archive file existed at all. The gcc linker treats archive files in an "a la carte" fashion pulling only objects that it needs. For unknown reasons it chose to link in the gcc versions of the system calls rather than the bsp archive versions. The cmake "add_library" setting was changed from STATIC to OBJECT which produces an object file with the library rather than an archive. This forces the linker to use the BSP syscall definitions. After this change was made, the crashes were resolved.

# Project Successes
Where much went wrong during this project, several approaches worked extremely well and went smoothly. QEMU proved to be a complete success and allowed the vast majority of obscure memory layout and CPU architecture bugs to be solved quickly and easily. It also allowed for fast iteration. When the BSP for the stm32f446 was created it was only a matter of hours before the models worked on the hardware. Debugging these issues on a development board could have easily doubled the time it took to solve them. CMake though having a steep learning curve for new-comers allowed for flawless breakdown of the project into separate libraries. The use of CMake presets allow for very easily swapping bsp's or compilation configurations and greatly ease project organization. Google-test unit tests saved many hours of bug fixing by discovering bugs in the circular buffer and parser before the code was ever run on the system.

SOLID design principles were used during this project and proved to be completely necessary for success. Separation of concerns, and dependency inversion were key ideas when splitting the BSP from the application code and model code. The coupling between application, models and BSP was minimized as much as possible and the result is that new models can be swapped in or out easily and it is also much easier to port the code to new hardware.

# Project Code Layout
The embedded code is organized into modules by directory

source/app: High level application code and glue logic. This handles high level functionality such as data transmission and running the models at a high level.

source/bsp: Contains the code for each embedded target, the goal is to completely shield all other code in the system from any low level embedded code. This allows the project to be rapidly ported to a new target with minimal changes to code outside the bsp.

source/models: Contains all code related to tensorflow lite micro models.

source/tests: gtest unit tests

# Experiments and Data
## CIFAR Image Classification
The CIFAR-10 (Canadian Institute for Advanced Research) is a set of 60,000 32x32 color images broken down into 10 classifications. (see https://cave.cs.toronto.edu/kriz/cifar.html) A Pre-trained model taken from the mlcommons/tiny project was used as a test to verify and benchmark the implementation.

## Test Scripts
Two tests scripts were written which follow the same steps but differ in communication method:
test_01_serial.py: Connects to a serial device at /dev/ttyUSB0 and is used for communication with physical boards.
test_02_tcp.py: Connects to the qemu uart TCP port at localhost:4444

Both tests execute the following steps:
1. Obtain an image from the locally downloaded cifar-10 database.
2. Convert the image into the format expected by the pretrained model.
3. Send the image to the device under test.
4. Receive, decode and print the inference results and stats.
5. Repeat steps 1-4 for 25 images.

## Experiment:
Using the NUCLEO-F446RE board, the clock was configured using the following values:
84Mhz
131.5Mhz
179Mhz
And test_01_serial.py was run.

## Results
The transmit time was an average of 0.248302 seconds with a standard deviation of 0.000250.
Each of the clock values had the following inference times:
| Clock Speed | Average Inference Time |
|-------------|------------------------|
| 84Mhz       | 16.426s                |
| 131.5Mhz    | 10.394s                |
| 179Mhz      | 7.555s                 |
![Clock Speed vs Inference Speed](img/clock_vs_inference.png)

Doubling the clock speeds results in approximately half the inference time with a mostly-linear dependence between clock and inference time.

The data collected from this experiment can be found here:
scripts/ml_data/experiment_results_clock.csv

Patches for changing the clock speed are located in the /patches directory

/patches/131_Mhz_clock.patch
/patches/179_Mhz_clock.patch

```bash
#use git apply for each patch respectively
#you will need to rebuild each time a patch is applied.
#To switch to another clock speed ensure you run a
#git reset --hard to clear the previous patch.
git apply ./patches/131_Mhz_clock.patch
```

# Further Work
1. Perform additional experiments to further optimize inference time. This could include adding hardware floating point support, changing optimization settings or using machine learning optimized math libraries.
2. Port the project to new hardware. Adding an additional BSP for a board like the ESP32 or STM32F401 "Black-Pill" board.
3. Training custom networks with tensorflow or optimizing existing models to measure performance trade offs.
4. Training custom networks to perform tasks or run motors or interfacing networks with hardware sensors.

# Conclusions
This was a challenging project that initially seemed like it would be easy but ran into many technical hurdles. Ultimately it produced a clean launchpad for further study and demonstrated a successful implementation of a tinyML application on a relatively low power embedded device

## Basic Setup Instructions

The following instructions describe how to build and run the
application on a QEMU-emulated target. No physical hardware is
required.

Run steps 1–4 on the Linux host. Run steps 5–7 inside Docker.

### System Requirements

- Linux host with Docker Engine installed
- Git, curl, and tar
- Host Python 3 with venv support for the image classification client
- Internet connectivity for downloading dependencies
- Sudo privileges for Docker operations

### Step 1. Install and verify Docker

Follow the official Docker installation instructions:

https://docs.docker.com/engine/install/ubuntu/

Verify the installation:

```bash
sudo docker run --rm hello-world
```

### Step 2. Clone the repository

```bash
git clone https://github.com/mmyers-eng/GRAD_EECE_7330.git
cd GRAD_EECE_7330
```

### Step 3. Set up the development environment

```bash
./setup.sh
```

This script performs the following operations:

- Initializes and downloads Git submodules.
- Downloads and extracts GoogleTest.
- Builds the Docker image with the host user's UID and GID.

> **Important:** Run `./setup.sh` as a regular user.
> Running the entire script with sudo may create root-owned
> directories and cause permission errors during compilation.

### Step 4. Launch the Docker container

From the repository root on the host machine:

```bash
./launch_docker.sh
```

The repository is mounted at `/workspace` inside the container.

Verify the container environment:

```bash
whoami
id
pwd
```

The expected username is `developer`, and the working directory
should be `/workspace`.

### Step 5. Build the TensorFlow Lite Micro (TFLM) library

Inside the Docker container:

```bash
cd /workspace/source
./build_lib.sh
```

The initial compilation may take 30 minutes or longer,
depending on the host machine. The library generally needs
to be built only once unless its dependencies or build
configuration change.

Verify that the library was generated:

```bash
ls -lh lib/microlite/libtensorflow-microlite.a
```

### Step 6. Build the application

Inside the Docker container, from `/workspace/source`:

```bash
./build_emu.sh
```

### Step 7. Choose a QEMU mode inside Docker

From `/workspace/source`, run **one** launcher at a time. For image classification,
go straight to the two-terminal instructions below. For a console-only run,
use `./launch_emu.sh`. Press Ctrl+A, then X to exit QEMU.

## Test Instructions: Image Classification on QEMU

Use two terminals on the **same Linux host**. If using SSH, connect both to
the same node. Examples assume the checkout is at `~/GRAD_EECE_7330`.
Complete steps 1–5 above once. No physical board is needed.

| Terminal | Environment | Working directory | Role |
| --- | --- | --- | --- |
| 1 | Docker | `/workspace/source` | Build the firmware and run QEMU |
| 2 | Linux host | `~/GRAD_EECE_7330/scripts` | Send CIFAR-10 images and log results |

### Terminal 1 — start on the host

Skip this block if already inside the container from step 4.

```bash
cd ~/GRAD_EECE_7330
./launch_docker.sh
```

**Inside Docker**, build once or after firmware changes. Skip the build if
step 6 just succeeded.

```bash
cd /workspace/source
./build_emu.sh
./launch_emu_sock.sh
```

Leave QEMU running. The socket launcher connects the emulated UART to
`127.0.0.1:4444`. Docker uses host networking, so the host client can reach
this port through localhost. A quiet terminal while waiting for data is normal.

### Terminal 2 — stay on the host

On Debian/Ubuntu, install the host dependencies once.

```bash
sudo apt update
sudo apt install -y python3 python3-venv curl tar
```

Set up the virtual environment and download CIFAR-10 once, or rerun after
a failed setup or a change to requirements.txt.

```bash
cd ~/GRAD_EECE_7330/scripts
./setup_scripts.sh
```

For **each test**, run the following on the host. Calling the virtual
environment's Python directly works without activating it in your shell.

```bash
cd ~/GRAD_EECE_7330/scripts
.venv/bin/python test_02_tcp.py
```

The client sends 25 images and logs labels, transmission times, inference
times and responses to the terminal and `scripts/test_serial.log`.

### Troubleshooting

| Symptom | Action |
| --- | --- |
| `qemu-system-arm: command not found` | Launch Docker from the host checkout and run QEMU inside it. |
| Missing ELF | In Docker, run `cd /workspace/source` and `./build_emu.sh`. Check for `build_stm32_qemu/embedded_app.elf`. If the build fails, check step 5. |
| `ensurepip is not available` | Install the package matching the host Python version (e.g. `sudo apt install python3.12-venv`) and rerun `./setup_scripts.sh` on the host. |
| Connection refused | Check that Terminal 1 is running `./launch_emu_sock.sh` on the same node. On the host, check for port 4444 with `ss -ltn`. |

## QEMU Debug instructions

After step 6, stop any running QEMU session. In Terminal 1 **inside Docker**, run

```bash
cd /workspace/source
./debug_emu.sh
```

In a second terminal **on the same host**, launch another container.

```bash
cd ~/GRAD_EECE_7330
./launch_docker.sh
```

**Inside the second container**, start GDB.

```bash
cd /workspace/source
gdb-multiarch ./build_stm32_qemu/embedded_app.elf
```

At the GDB prompt, connect to the paused emulator.

```gdb
target remote 127.0.0.1:1234
break main
continue
```

For more information about GDB commandline debugging:
https://man7.org/linux/man-pages/man1/gdb.1.html

# Hardware Setup
## Required Equipment
1. NUCLEO-F446RE development board.
2. TTL PL2303 USB to serial converter: Note these are commonly sold 
   as "Raspberry pi usb serial cables" and can be purchased very inexpensively.
   
## Required Software:
1. STM32 CUBE IDE https://www.st.com/en/development-tools/stm32cubeide.html
2. Build environment above set up including the steps to run
   "Test Instructions: Image Classification on QEMU" above.

## ESD
Be mindful of ESD (Electrostatic Discharge) when handling the board or serial connector.
ESD can be particularly destructive in low humidity environments. Using a grounded ESD mat and wrist strap is ideal.

## Instructions
![Connection Diagram](img/board.png)
1. Connect the PL2303 cable as follows:
black ground: Board Pin 20
white RX into USB port: Board Pin 21
green TX out of the USB port: Board Pin 33
See the color coded diagram above.
2. Launch the Docker container from the repository root on the host.
``` bash
./launch_docker.sh
```
3. Build the firmware inside Docker.
``` bash
cd /workspace/source
./build_stm32f446.sh
```
4. Locate the embedded elf file in  source/build_stm32f446/embedded_app.elf
5. Open stm32 cube ide.
6. Import the .cproject in the root directory of this git repo.
7. If the qemu_app.launch debug launch configuration is not already
   visible in the project (under "debug as") import it from the root
   directory of this git repo.
8. Plug the st-link usb connection from the board into the PC.
9. Using the debug launch config load source/build_stm32f446/embedded_app.elf
   onto the system.
10. Run the serial client on the host after completing the Python setup above.
``` bash
cd ~/GRAD_EECE_7330/scripts
source .venv/bin/activate
python3 test_01_serial.py
```
## Photo of Test Setup
![Photo](img/board_photo.png)

