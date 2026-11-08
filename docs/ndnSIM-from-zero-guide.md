# ndnSIM From Zero: A Practical Learning Manual

> **Audience:** someone who has never programmed, used Linux, or studied computer networking.  
> **Goal:** learn enough programming, ns-3, NDN, and ndnSIM to build, run, inspect, modify, and explain simulations.  
> **Status:** this is a substantial beginner's manual tailored to the checkout at `/home/pratick/ndnSIM/ns-3`. It is intended to grow into a textbook over time; it is not literally a thousand printed pages yet.

## How to use this manual

Read in order the first time. Do not try to memorize every acronym. For each chapter:

1. Read the explanation once without typing.
2. Repeat the commands in a terminal, one command at a time.
3. Change one thing in an example and run it again.
4. Attempt the exercises before reading their solutions.
5. Keep a notebook with the question, the change you made, what you expected, and what happened.

When a command starts with `$`, type the part after `$`; do not type the dollar sign. Commands below assume Bash on Linux and that this repository is available. Paths and build commands may differ in a different ndnSIM version.

This manual distinguishes three kinds of information:

- **Concept:** an idea that applies broadly to network simulation.
- **This checkout:** how the code in this repository is organized and run.
- **Exercise:** a small task you can try, followed by a worked solution.

## Table of contents

1. [What ndnSIM is](#1-what-ndnsim-is)
2. [Your computer, files, and terminal](#2-your-computer-files-and-terminal)
3. [Programming essentials for reading C++](#3-programming-essentials-for-reading-c)
4. [Networking before simulation](#4-networking-before-simulation)
5. [Named Data Networking](#5-named-data-networking)
6. [What ns-3 simulates](#6-what-ns-3-simulates)
7. [How an ndnSIM program is assembled](#7-how-an-ndnsim-program-is-assembled)
8. [Build and run this checkout](#8-build-and-run-this-checkout)
9. [Your first NDN simulation](#9-your-first-ndn-simulation)
10. [The main ndnSIM components](#10-the-main-ndnsim-components)
11. [Tracing, logging, and understanding results](#11-tracing-logging-and-understanding-results)
12. [Hands-on labs with solutions](#12-hands-on-labs-with-solutions)
13. [Build a small custom consumer application](#13-build-a-small-custom-consumer-application)
14. [Wireless simulations](#14-wireless-simulations)
15. [Experiment design and reproducibility](#15-experiment-design-and-reproducibility)
16. [A component-by-component learning roadmap](#16-a-component-by-component-learning-roadmap)
17. [Troubleshooting](#17-troubleshooting)
18. [Glossary](#18-glossary)

---

## 1. What ndnSIM is

### 1.1 The short explanation

**ndnSIM is a network simulator for Named Data Networking (NDN).** It lets you write a program describing a network, run that network in simulated time, and collect measurements without needing a room full of physical routers and radios.

ndnSIM is built on **ns-3**. ns-3 supplies general simulation machinery and many network models. ndnSIM adds NDN packet forwarding, NDN applications, names, forwarding strategies, caches, and links between NDN and ns-3 devices.

The repository you have is a customized ns-3/ndnSIM checkout. It includes standard examples and project-specific ndnADC examples and changes. Therefore, when learning, always tell the difference between:

- upstream ns-3 concepts;
- ndnSIM concepts;
- additions made specifically in this checkout, such as `ConsumerNdnAdc` and BANC transport pacing.

### 1.2 Why simulate?

Suppose you want to know whether a new Interest-sending algorithm improves performance. A physical experiment might require many devices, a controlled radio environment, repeated trials, and packet captures. A simulation can make a controlled model of the network and repeat the same experiment with different parameters.

A simulation is a **model**, not the real world. It is useful when its assumptions are understood. If a propagation model, queue, or forwarding strategy is wrong for the question, the output can be precise and still misleading.

### 1.3 Simulation vocabulary

- **Scenario:** the complete experiment setup: nodes, links, applications, parameters, and run time.
- **Model:** code that approximates some real system, such as Wi-Fi transmission or a queue.
- **Event:** an action scheduled for a simulated time, such as “send an Interest at 0.2 seconds.”
- **Simulation time:** time inside the model. It can advance much faster than wall-clock time.
- **Trace:** a measurement emitted by a model, such as a packet sent or a rate changed.
- **Run:** one execution of a scenario with a given seed and parameter set.
- **Metric:** a value used to compare runs, such as throughput, delay, or packet loss.

### 1.4 What ndnSIM is not

ndnSIM is not a packet capture tool for a live network. It does not execute a real wireless transmission. It does not prove that a protocol will behave exactly the same on hardware. It provides a programmable, repeatable model to test hypotheses.

### Exercise 1

In your own words, explain the difference between a simulation and a live network experiment.

**Worked answer:** A simulation executes models of network behavior in software and simulated time. A live experiment uses actual devices and links. A simulation is easier to repeat and control, but its conclusions depend on the accuracy and assumptions of its models.

---

## 2. Your computer, files, and terminal

### 2.1 A file path is an address for a file

The path `/home/pratick/ndnSIM/ns-3/src/ndnSIM/examples/ndn-simple.cpp` names a file. The slash separates directories. The last part, `ndn-simple.cpp`, is the filename. A path beginning with `/` is an **absolute path**; it starts at the filesystem root. A path without the leading slash is usually relative to your current directory.

The terminal is a text interface where you type commands. A shell reads each command and asks the operating system to run it.

Useful commands:

```bash
pwd                 # print the current directory
ls                  # list files here
ls -la              # include hidden files and details
cd /home/pratick/ndnSIM/ns-3  # move into the ns-3 directory
cd ..               # move to the parent directory
```

The `#` begins a comment in the examples above. Do not include the comment when entering a command if you prefer.

### 2.2 Reading files without changing them

```bash
less README.md
```

In `less`, use the arrow keys or Page Up/Page Down. Press `q` to quit. To search, press `/`, type a word, then Enter. `rg` searches text quickly:

```bash
rg -n "StackHelper" src/ndnSIM/examples
```

This searches for `StackHelper` and shows file names and line numbers.

### 2.3 Editing and saving

Use a code editor to edit `.cpp`, `.hpp`, and `.md` files. C++ source files commonly end in `.cpp`; header files commonly end in `.h` or `.hpp`. A header declares names and interfaces. A source file contains function implementations.

Make one small change at a time. Save the file before building. If something breaks, compare the changed lines with the original and read the first compiler error carefully.

### Exercise 2

Move to the simulator directory and list its examples.

**Worked solution:**

```bash
cd /home/pratick/ndnSIM/ns-3
ls src/ndnSIM/examples
```

You should see files such as `ndn-simple.cpp`, `ndn-simple-wifi.cpp`, and the `ndn-ndnadc-*.cpp` examples.

---

## 3. Programming essentials for reading C++

You do not need to become an expert programmer before opening ndnSIM. You do need to recognize the building blocks below.

### 3.1 Values and variables

A **value** is information, such as the number `5` or the text `"/news/story"`. A **variable** is a named place where a program keeps a value.

```cpp
int nodeCount = 5;
double delaySeconds = 0.01;
bool useWifi = true;
std::string prefix = "/news";
```

- `int` stores whole numbers.
- `double` stores numbers with a fractional part.
- `bool` is `true` or `false`.
- `std::string` stores text.
- `=` assigns a value. `==` checks whether two values are equal.

The `;` ends most C++ statements.

### 3.2 Expressions and units

An **expression** computes a value:

```cpp
double bitsPerSecond = bytes * 8.0 / seconds;
```

If `bytes` is a number of bytes and `seconds` is a duration, the expression converts bytes to bits and divides by time. Always ask what units a value uses. A common bug is dividing bytes by a rate measured in bits per second.

### 3.3 Conditions

```cpp
if (delaySeconds > 0.1) {
  std::cout << "Large delay\n";
} else {
  std::cout << "Small delay\n";
}
```

The condition in parentheses is checked. The first block runs when it is true; `else` is the alternative.

### 3.4 Repetition with loops

```cpp
for (int i = 0; i < 3; ++i) {
  std::cout << i << "\n";
}
```

This starts `i` at zero, repeats while `i < 3`, and adds one to `i` after each repetition. It prints 0, 1, and 2.

### 3.5 Functions

A function is a named block of code that performs a job:

```cpp
double BitsPerSecond(double bytes, double seconds)
{
  return bytes * 8.0 / seconds;
}
```

`double` before the name means the function returns a number. The names inside parentheses are inputs called **parameters**. `return` gives back the result.

### 3.6 Classes and objects

A **class** describes a kind of object. An **object** is one instance of that class. For example, an ns-3 `Node` object represents a simulated node. A class can contain data and functions that operate on that data.

You will often see:

```cpp
NodeContainer nodes;
nodes.Create(3);
```

`NodeContainer` is a helper class that holds references to nodes. `Create(3)` creates three nodes.

### 3.7 Pointers and `Ptr<T>`

A pointer refers to an object that lives elsewhere in memory. ns-3 commonly uses its reference-counted smart pointer called `Ptr<T>`:

```cpp
Ptr<Node> node = nodes.Get(0);
```

Read this as “`node` refers to the first Node object.” You usually do not manually delete an ns-3 `Ptr`.

The `->` operator calls a function on an object through a pointer:

```cpp
node->GetId();
```

The `.` operator calls a function on a value directly:

```cpp
nodes.Get(0);
```

### 3.8 Includes and namespaces

An include asks the compiler to read declarations from another file:

```cpp
#include "ns3/core-module.h"
```

Namespaces group names and prevent collisions. `ns3::Node` means the type named `Node` inside namespace `ns3`. Some ns-3 examples use `using namespace ns3;` to avoid writing `ns3::` repeatedly.

### 3.9 Compiler errors

The compiler checks C++ source and turns it into machine code. A compiler error is a message saying it could not understand or build something. Start with the **first** error, not the last. Later messages can be consequences of the first one.

Common causes:

- missing semicolon;
- misspelled variable or function name;
- missing header include;
- using the wrong type;
- unmatched `{` or `}`;
- setting an attribute that the object does not define.

### Exercise 3

What does the following print?

```cpp
int x = 2;
int y = 3;
std::cout << x + y << "\n";
```

**Worked answer:** It prints `5`. `x` holds 2, `y` holds 3, and `+` adds them.

### Exercise 4

If a packet is 1,000 bytes and takes 2 seconds to transfer, calculate the average bit rate.

**Worked answer:** One byte is eight bits, so `1000 * 8 / 2 = 4000` bits per second, or 4 kb/s using decimal units.

---

## 4. Networking before simulation

### 4.1 A network moves packets

A network is a set of devices that exchange information. Information is divided into **packets**. A packet has control information, such as where it came from or what it is asking for, and possibly content bytes.

- A **host** runs applications.
- A **router** forwards packets between links.
- A **link** connects devices.
- A **protocol** is a set of rules for communicating.
- A **queue** temporarily stores packets waiting to be sent.

### 4.2 Rate, size, delay, and loss

- **Packet size:** usually bytes or bits.
- **Rate / bandwidth:** bits per second (bit/s, kb/s, Mb/s).
- **Propagation delay:** time for a signal to travel across a link.
- **Queueing delay:** time spent waiting in a queue.
- **RTT:** round-trip time from request transmission until its response arrives.
- **Packet loss:** a packet that fails to reach its intended receiver.
- **Throughput:** successfully delivered data per unit time.

Do not confuse link rate with application throughput. A 10 Mb/s link does not guarantee 10 Mb/s of application data; contention, packet headers, retransmissions, and idle time consume capacity.

### 4.3 Protocol layers

Networking systems are often described in layers. An application creates information; a transport or forwarding layer handles delivery; a link layer manages transmission over a local link; a physical layer models radio or electrical signals. ns-3 lets a scenario combine models from several layers.

NDN is not merely IP with different packet names. Its forwarding is based on requested content names, and a Data packet can come from a cache or any reachable node that has matching content.

### Exercise 5

Can throughput be higher than the link's configured rate?

**Worked answer:** Not over that link for a sustained transfer when both values use the same units and measurement interval. A short measurement can appear larger because of burstiness or accounting differences, but a link cannot continuously carry more bits per second than its physical capacity.

---

## 5. Named Data Networking

### 5.1 Communication asks for named content

In NDN, a consumer sends an **Interest** asking for content by name. A node with matching Data can return a **Data** packet. The consumer does not need to name the producer's IP address.

Example name:

```text
/school/course/week1/slide3
```

This is a hierarchical name made of components separated by `/`. It is not a file path on the computer unless an application gives it that meaning.

### 5.2 Interest and Data

- **Interest:** request for a named Data packet or a name prefix.
- **Data:** packet containing a name, content, and typically a signature.
- **Name matching:** determines whether Data satisfies an Interest.
- **Pending Interest Table (PIT):** remembers Interests awaiting Data and where they arrived from.
- **Forwarding Information Base (FIB):** maps name prefixes to possible outgoing faces.
- **Content Store (CS):** cache of recently received Data packets.

### 5.3 A simplified Interest/Data journey

Imagine Consumer A requests `/story/part1`.

1. A creates an Interest for `/story/part1`.
2. Its NDN stack checks whether the Data is already in its Content Store.
3. If not, forwarding looks for an appropriate route in the FIB.
4. A forwarder records the incoming face in its PIT and sends the Interest onward.
5. A producer or cache with matching Data sends a Data packet back.
6. The PIT guides the Data toward the requester and is removed when satisfied.
7. Nodes may cache the Data, so later Interests can be answered closer to the consumer.

This is simplified. Real forwarding strategies, retransmissions, multiple paths, and link-layer behavior add details.

### 5.4 Faces and links

A **face** is NFD's communication endpoint. It can connect to another node over a device, connect to an application inside the same node, or represent another transport. A face is not exactly the same thing as a physical device, although a face often uses one.

### 5.5 Forwarding strategy

A forwarding strategy decides how to forward an Interest. Examples may use multicast, best-route, or a custom strategy. Strategy behavior can change which paths are explored and therefore affect delay, load, and cache hits.

### Exercise 6

Why can an NDN consumer receive Data from a router instead of the original producer?

**Worked answer:** The router may have cached matching Data in its Content Store. Since the Interest asks for named content rather than a specific host, the cache can satisfy it.

### Exercise 7

What is the difference between a name prefix and an IP address?

**Worked answer:** A name prefix identifies a group or hierarchy of content names, such as `/news`. An IP address identifies a network interface or endpoint in an IP network. NDN forwarding decisions are based on names and FIB entries, rather than requiring the consumer to address the content producer directly.

---

## 6. What ns-3 simulates

### 6.1 Discrete-event simulation

ns-3 is a **discrete-event simulator**. It does not update every object continuously at every tiny time step. Instead, it maintains a calendar of events. If the next event is at 0.25 seconds, simulated time jumps to 0.25 and that event runs.

Example:

```cpp
Simulator::Schedule(Seconds(1.0), &SendPacket);
Simulator::Stop(Seconds(5.0));
Simulator::Run();
Simulator::Destroy();
```

This schedules a function one simulated second in the future, ends the simulation at five seconds, executes the event calendar, then cleans up simulator state.

### 6.2 Main ns-3 building blocks

- **Node:** a simulated computer or router.
- **NetDevice:** a network interface on a node.
- **Channel:** shared medium connecting compatible devices.
- **Application:** traffic source or sink, such as an NDN consumer.
- **Helper:** convenience object that configures and installs other objects.
- **Attribute:** a named, configurable parameter exposed by an ns-3 object.
- **Trace source:** an observable event or value change.
- **Object / TypeId:** ns-3 runtime object and type-registration system.

### 6.3 Helpers reduce repeated setup

An ns-3 helper configures complicated objects for you. For example, `PointToPointHelper` installs point-to-point devices and a channel. `WifiHelper` configures Wi-Fi devices. ndnSIM's `StackHelper` installs an NDN stack, and `AppHelper` installs NDN applications.

Helpers do not remove the underlying components. When a helper behaves unexpectedly, inspect its source or output logs to learn which objects it created.

### 6.4 Attributes

An attribute is a setting with a name and a type. For example:

```cpp
consumer.SetAttribute("Frequency", DoubleValue(100.0));
```

This sets an attribute named `Frequency` to the floating-point value 100. Attribute names are case-sensitive. The target object's `TypeId` must register that attribute.

### 6.5 Randomness

Many models use random values. ns-3 supports random-variable streams and run numbers so experiments can be repeated. If two runs use different random streams, their results may differ even if the source code is unchanged.

### Exercise 8

Does `Simulator::Run()` mean “run for five real seconds” in the code above?

**Worked answer:** No. `Simulator::Stop(Seconds(5.0))` sets a simulated-time limit. The wall-clock duration depends on the scenario size, computer, and models.

---

## 7. How an ndnSIM program is assembled

A common C++ ndnSIM example follows this pattern:

1. Include module headers.
2. Define `main` and optional command-line parameters.
3. Create nodes.
4. Install network devices and channels.
5. Add mobility if needed.
6. Install NDN stacks.
7. Configure routes and strategies.
8. Install producer and consumer applications.
9. Connect traces.
10. Set stop time, run, and destroy the simulator.

Very small schematic example:

```cpp
#include "ns3/core-module.h"
#include "ns3/network-module.h"
#include "ns3/point-to-point-module.h"
#include "ns3/ndnSIM-module.h"

int main(int argc, char* argv[])
{
  ns3::NodeContainer nodes;
  nodes.Create(2);

  ns3::PointToPointHelper link;
  link.SetDeviceAttribute("DataRate", ns3::StringValue("5Mbps"));
  link.SetChannelAttribute("Delay", ns3::StringValue("10ms"));
  link.Install(nodes);

  ns3::ndn::StackHelper ndn;
  ndn.SetDefaultRoutes(true);
  ndn.Install(nodes);

  ns3::Simulator::Stop(ns3::Seconds(5));
  ns3::Simulator::Run();
  ns3::Simulator::Destroy();
}
```

The code above makes two nodes and a link and installs NDN stacks. It has no producer or consumer yet, so it does not request content.

### Topology versus forwarding

A topology says which nodes and links exist. Forwarding configuration says how Interests travel through that topology. A physically connected graph does not guarantee that an NDN Interest has a usable route.

### Applications

An application creates or consumes traffic. In examples, `Producer` serves content under a prefix. `ConsumerCbr` sends Interests at a configured frequency. `ConsumerNdnAdc` in this checkout implements the project's ndnADC consumer control.

### Exercise 9

If you install nodes and links but no consumer or producer, will the simulation create application Interests by itself?

**Worked answer:** No. A topology alone does not generate NDN application traffic. Install applications that send Interests or otherwise create packets.

---

## 8. Build and run this checkout

### 8.1 Find the correct directory

The Waf command must be run from the ns-3 directory:

```bash
cd /home/pratick/ndnSIM/ns-3
```

This directory contains `waf`, `src`, `examples`, and `build`.

### 8.2 Build a project example

```bash
./waf build --target=ndn-ndnadc
```

The target name omits the `.cpp` extension. A successful build reports a finished build. The generated executable is under `build/`.

Build the Wi-Fi and 40-node project examples:

```bash
./waf build --target=ndn-ndnadc-wifi --target=ndn-ndnadc-multi-node
```

### 8.3 Run an example

```bash
./waf --run 'ndn-ndnadc'
```

The quotes group the program and its arguments into one string. Use the example's command-line options after its name:

```bash
./waf --run 'ndn-ndnadc --delayRatio=0.8'
```

In this small example, `delayRatio` is an injected feedback value used to exercise the consumer rate logic. A value below 1 should result in a rate reduction; a value above 1 should result in an additive increase. This is a controlled code-path demonstration, not a wireless performance result.

### 8.4 Get help

Examples built with `CommandLine` usually accept help options. Try:

```bash
./waf --run 'ndn-ndnadc --PrintHelp'
```

If an option is not shown, inspect the example's `cmd.AddValue(...)` lines. Application attributes set inside the example may not be available as command-line arguments unless the example exposes them.

### 8.5 Build versus run

- **Build:** compile source into executable code.
- **Run:** execute a chosen simulation scenario.
- **Test:** run a test suite that checks expected behavior.

Changing source requires rebuilding the affected target before running it. If you run an old binary, you will not see your source changes.

### Exercise 10

Build and run the small ndnADC example with a feedback ratio of 1.2.

**Worked solution:**

```bash
cd /home/pratick/ndnSIM/ns-3
./waf build --target=ndn-ndnadc
./waf --run 'ndn-ndnadc --delayRatio=1.2'
```

---

## 9. Your first NDN simulation

Start with a simple topology: one consumer, one forwarder, and one producer.

### 9.1 Identify the example

Open:

```text
src/ndnSIM/examples/ndn-simple.cpp
```

Read it from top to bottom and mark where it:

- creates nodes;
- installs links;
- installs NDN stacks;
- chooses forwarding strategy;
- installs the producer;
- installs the consumer;
- starts and stops applications;
- runs the simulator.

Then read `src/ndnSIM/examples/ndn-ndnadc.cpp`, which is the small project-specific example.

### 9.2 Content prefix must match

If a producer serves `/example/data`, a consumer asking for `/different/data` will not receive that content from the producer. Names are part of routing and matching. Check prefix spelling and capitalization.

### 9.3 Start and stop times

An application can be installed on a node and then started later:

```cpp
ApplicationContainer apps = helper.Install(node);
apps.Start(Seconds(1.0));
apps.Stop(Seconds(8.0));
```

It runs from simulated second 1 to second 8. A producer is often started before a consumer, though NDN consumers can retry if the producer starts later.

### 9.4 Understand the output

Trace output may show event time, packet counts, delay, throughput, or rate. Before interpreting a number, identify:

1. its unit;
2. which node or application generated it;
3. whether it is instantaneous or averaged;
4. whether the measurement includes retransmissions;
5. whether it measures sent or successfully received traffic.

### Exercise 11

The consumer sends Interests for `/alpha`, while the producer serves `/Alpha`. Are those names necessarily equal?

**Worked answer:** No. NDN name components are not generally treated as case-insensitive text. Use exactly matching names unless the application intentionally uses a prefix or other matching rule.

---

## 10. The main ndnSIM components

This chapter is a map. Learn each component by tracing one packet through it rather than reading every source file in isolation.

### 10.1 ns-3 core

The `core` module provides simulation time, events, logging, random variables, attributes, and object infrastructure. Useful ideas include `Simulator`, `Time`, `EventId`, `Object`, and `TypeId`.

**Learn:** scheduling events, stopping runs, configuring attributes, reading logs.

### 10.2 Network and internet modules

These provide nodes, packets, devices, channels, addressing, and many IP models. ndnSIM uses ns-3's nodes and devices while adding NDN forwarding.

**Learn:** `NodeContainer`, `NetDeviceContainer`, device installation, channels, packet size, and traces.

### 10.3 Point-to-point and CSMA

Point-to-point links connect two devices with configured rate and delay. CSMA models a shared wired medium.

**Learn:** link rate, propagation delay, device queues, bottleneck links, and pcap output.

### 10.4 Wi-Fi

The Wi-Fi model has PHY and MAC behavior, a channel, contention, retransmissions, and queues. It can be used in ad hoc mode or infrastructure mode depending on configuration.

**Learn:** Wi-Fi standard, PHY modes, MAC mode, propagation, range, contention, queue limits, and PHY traces. Do not assume a configured PHY rate equals application throughput.

### 10.5 Mobility and propagation

Mobility models assign position and movement to nodes. Propagation models estimate how signal power changes with distance and environment. Together they affect whether wireless packets can be received.

**Learn:** position allocators, constant position, constant velocity, random waypoint, propagation loss, and receive range.

### 10.6 ndnSIM stack

The NDN stack is installed on ns-3 nodes. It contains or connects NFD forwarding components and NDN faces.

**Learn:** `StackHelper`, Content Store configuration, route setup, strategy choice, and how applications connect to the stack.

### 10.7 NDN applications

Applications generate and consume Interests/Data. Examples include Producer, ConsumerCbr, ConsumerZipfMandelbrot, and custom apps.

**Learn:** application start/stop, prefix, payload size, frequency, interest lifetime, sequence numbers, retransmissions, and trace sources.

### 10.8 NFD forwarding components

The NFD forwarder processes Interests and Data using tables and strategies. Important concepts include faces, FIB, PIT, Content Store, forwarding strategies, and link service.

**Learn:** how an Interest enters NFD, selects an outgoing face, creates PIT state, and how Data returns.

### 10.9 ndn-cxx packet types

ndn-cxx provides NDN names, Interests, Data, encodings, and Link Protocol (LP) packet facilities. ndnSIM includes a version under `src/ndnSIM/ndn-cxx`.

**Learn:** `Name`, `Interest`, `Data`, wire encoding, LP packet fields, and tags.

### 10.10 Faces and transports

An NFD face connects forwarding to an application or a transport. A transport connects NDN packets to a lower-level mechanism, often an ns-3 `NetDevice`.

In this checkout, `src/ndnSIM/model/ndn-net-device-transport.cpp` is important for understanding how NDN packets go onto ns-3 devices and how the project-specific BANC scheduler interacts with those sends.

### 10.11 Traffic control and queues

Queues store packets while waiting for transmission. Queue disciplines can decide which packet to send, mark, or drop. ns-3 traffic-control queue disciplines often sit on IP paths; ndnSIM's direct NDN transport may send through a device path that does not traverse a usual IP queue discipline. Always trace the actual packet path before assuming a QueueDisc affects NDN traffic.

### 10.12 Tracers and output

Tracers collect statistics such as application delay, throughput, packet counts, and cache hits. Trace sources emit events or value changes. These are related but not identical: a trace source is an instrumentation hook; a tracer may subscribe and aggregate data.

### 10.13 Bindings and build scripts

The build scripts decide which source files compile into modules and examples. If a new `.cpp` file is not registered in a `wscript`, the class may not be built. Python bindings expose selected C++ APIs to Python; not every C++ type is automatically available.

### 10.14 A useful source-reading order

For an example:

1. `src/ndnSIM/examples/ndn-simple.cpp`
2. `src/ndnSIM/helper/ndn-stack-helper.hpp/.cpp`
3. `src/ndnSIM/apps/ndn-consumer-cbr.hpp/.cpp`
4. `src/ndnSIM/apps/ndn-producer.hpp/.cpp`
5. `src/ndnSIM/model/ndn-l3-protocol.hpp/.cpp`
6. `src/ndnSIM/model/ndn-net-device-transport.hpp/.cpp`
7. NFD face and forwarding code under `src/ndnSIM/NFD/daemon/`

Do not begin by reading all of NFD. First locate the function reached by the packet you are following.

---

## 11. Tracing, logging, and understanding results

### 11.1 Trace sources

A trace source publishes a value or event. An application can connect a callback to it:

```cpp
app->TraceConnectWithoutContext("CurrentRate", MakeCallback(&OnRateChange));
```

The callback signature must match the trace. If the trace publishes old and new values, the callback needs parameters for both.

### 11.2 ns-3 logging

Logging is controlled by components. In this checkout, transport logs can be enabled like this:

```bash
NS_LOG='ndn.NetDeviceTransport=info' ./waf --run 'ndn-ndnadc-wifi --initialRateMbps=10'
```

The project transport logs BANC values such as channel, neighbor count, measured throughput, available bandwidth, allocated share, actual rate, queued bytes, queue delay, and delay ratio.

### 11.3 Use logs to answer questions

Do not merely collect a log file. Ask a concrete question:

- Does the queue grow under offered load?
- Does queue delay increase as the queue grows?
- Does an allocation change when neighbor count changes?
- Does the consumer rate react after receiving lower delay-ratio feedback?
- Does a cache hit avoid contacting the producer?

For each question, identify the exact variable or trace that answers it.

### 11.4 Throughput calculation

If a receiver gets `N` bytes during `T` seconds:

```text
throughput in bit/s = (N * 8) / T
```

To report decimal megabits per second:

```text
throughput in Mb/s = throughput in bit/s / 1,000,000
```

State the time interval and whether you count payload bytes or packet bytes.

### 11.5 Delay calculation

If an Interest is sent at (t_s) and matching Data arrives at (t_d):

```text
request-response delay = t_d - t_s
```

Be clear whether this is first Interest to Data (full delay), last retransmitted Interest to Data (last delay), or one RTT sample.

### Exercise 12

The simulator reports 2,400,000 bytes received over 4 seconds. What is the average throughput in Mb/s?

**Worked solution:** `2,400,000 * 8 / 4 = 4,800,000 bit/s`, or `4.8 Mb/s`.

---

## 12. Hands-on labs with solutions

Work these in order. Use copies of examples if you want to keep the original unchanged.

### Lab 1: Run the smallest project example

**Task:** build and run `ndn-ndnadc`.

**Commands:**

```bash
cd /home/pratick/ndnSIM/ns-3
./waf build --target=ndn-ndnadc
./waf --run 'ndn-ndnadc'
```

**Expected learning:** the difference between building and running; a command-line option can affect application behavior.

**Solution explanation:** `waf build` compiles the target. `waf --run` starts a simulator program. The example creates its nodes and applications in source code; command-line values change only options the example registered.

### Lab 2: Lower and raise injected feedback

**Task:** run once with a ratio below 1 and once above 1.

```bash
./waf --run 'ndn-ndnadc --delayRatio=0.8'
./waf --run 'ndn-ndnadc --delayRatio=1.2'
```

**Expected:** the first should reduce the displayed rate; the second should increase it additively.

**Solution explanation:** the example passes `DelayRatio` into `ConsumerNdnAdc`. The consumer's `UpdateRate` chooses a decrease branch below 1 and an increase branch at or above 1. This isolates the consumer logic from wireless effects.

### Lab 3: Change payload size

**Task:** find where the example sets producer payload size. Change it from 1200 bytes to 600 bytes, rebuild, and run.

**Expected:** packet count, packetization, and possibly throughput/delay statistics change. Do not expect the bit rate to automatically double; control intervals and network behavior also matter.

**Worked solution:** search the example:

```bash
rg -n "PayloadSize" src/ndnSIM/examples/ndn-ndnadc.cpp
```

Change the `UintegerValue` to 600, save, and rebuild the same target. The setting configures the Producer application.

### Lab 4: Make the link slower

**Task:** find the point-to-point `DataRate` in `ndn-ndnadc.cpp`. Change one link from 5 Mb/s to 1 Mb/s. Predict what happens before running.

**Expected:** it can become a bottleneck. Queueing and delay can rise if the offered rate exceeds the link's service rate.

**Worked solution:** inspect the helper configuration and change only the selected link's DataRate string. Rebuild and run. Compare the same trace before and after. Record the configured link rate and the measured application throughput as separate quantities.

### Lab 5: Turn on BANC diagnostics

**Task:** run the Wi-Fi scenario with logging.

```bash
./waf build --target=ndn-ndnadc-wifi
NS_LOG='ndn.NetDeviceTransport=info' ./waf --run 'ndn-ndnadc-wifi --initialRateMbps=10'
```

**Expected learning:** a log line is a snapshot of the transport's calculated BANC state. Compare `Nf`, `Tpnow`, `Bava`, `rAllo`, and `Ri` across times.

**Worked solution:** `Nf` is the number of active MAC addresses known on the channel. `Tpnow` is the measured band byte rate. `rAllo` is the fair share from Equation (10). `Ri` is the rate after the BANC multiplier. The queue fields show pressure entering the pacing decision.

### Lab 6: Enable cwnd comparison mode

**Task:** run the optional modified congestion-window comparison.

```bash
./waf --run 'ndn-ndnadc-wifi --cwndComparison=1'
```

**Expected:** output includes `cwnd` updates. The application uses Equations (28) and (29) instead of D2Con's rate-based control.

**Worked explanation:** if the absolute feedback ratio is at least 1, Equation (28) increases the window. Below the slow-start threshold the increase is the ratio magnitude; above it the increase is divided by the current window. For a nonzero magnitude below 1, Equation (29) decreases the window with a floor of 1.

### Lab 7: Enable Equation (1) initialization

**Task:** run the optional Modified-SIRC initialization interval.

```bash
./waf --run 'ndn-ndnadc-wifi --modifiedSircInitialization=1'
```

**Expected:** for the first ten received Data packets, the interval is calculated from the average Data size and the configured 1 Mb/s sending rate. After that, normal D2Con interval scheduling is used.

### Lab 8: Run the 40-node example

**Task:** run ndnADC and CBR schemes.

```bash
./waf build --target=ndn-ndnadc-multi-node
./waf --run 'ndn-ndnadc-multi-node --scheme=ndnADC'
./waf --run 'ndn-ndnadc-multi-node --scheme=CBR'
```

**Expected:** a table of consumer-level packet, throughput, delay, and transmission metrics.

**Solution explanation:** compare each metric's unit and definition. One run is not enough for a strong scientific conclusion. Repeat with controlled random seeds and report mean and variation.

### Lab 9: Change a consumer start time

**Task:** in `ndn-ndnadc-multi-node.cpp`, find the schedule table for consumers. Change one start time by 0.5 simulated seconds. Rebuild and run.

**Expected:** the duration of contention changes; some consumers may see a different share and delay.

**Worked solution:** modify only one `startTime` field, rebuild `ndn-ndnadc-multi-node`, run the same scheme, and compare metrics. Do not also change topology or traffic rate in the same experiment.

### Lab 10: Create a wrong prefix on purpose

**Task:** change the consumer's prefix so it no longer matches the producer's prefix.

**Expected:** matching Data will not arrive from that producer, though a route could still send the Interest and it may time out or be answered by some other source.

**Worked solution:** restore the matching prefix. This demonstrates the difference between reachability (a route exists) and content availability (someone has matching Data).

### Lab 11: Find the application's TypeId attributes

**Task:** find the definition of `ConsumerNdnAdc::GetTypeId()` and list its attributes.

**Worked solution:**

```bash
rg -n "ConsumerNdnAdc::GetTypeId|AddAttribute" src/ndnSIM/apps/ndn-consumer-ndnadc.cpp
```

The attributes include initial and base rates, maximum bandwidth, data size, gamma, soft-window parameters, alpha, delay ratio, and the optional comparison switches. An attribute can be set through `AppHelper::SetAttribute` when the object registers it.

### Lab 12: Add one trace

**Task:** find how `CurrentRate` is connected in `ndn-ndnadc-wifi.cpp`. Add a similar callback for another trace source, such as `Cwnd`.

**Worked solution:** declare a callback with the signature expected by the trace, then call `TraceConnectWithoutContext` with the source name and `MakeCallback`. Rebuild the target. If the callback signature is wrong, the compiler or runtime trace connection will complain; compare it with existing trace callbacks.

---

## 13. Build a small custom consumer application

This is a learning outline, not a copy-and-paste complete app. Start by copying an existing consumer class and renaming it. Work incrementally.

### Step 1: Find the base class

Read `ndn-consumer.hpp` and one simple implementation such as `ndn-consumer-cbr.cpp`. Identify:

- how the app is registered;
- how `StartApplication` and `StopApplication` work;
- how `SendPacket` creates an Interest;
- how callbacks receive Data and timeouts;
- how an app schedules another send.

### Step 2: Declare your class

Create a header declaring a class derived from `Consumer`. Keep only the state you need. For example, a fixed-rate consumer needs a frequency or interval.

### Step 3: Register the class

Use ns-3 registration macros and a `GetTypeId()` method. `TypeId` tells ns-3 the class name, parent type, constructor, attributes, and traces.

### Step 4: Implement one behavior

Begin with a simple rule: schedule the next Interest after a fixed interval. Do not implement congestion control, retransmission changes, or tracing all at once.

### Step 5: Add one configurable attribute

Register a rate with a default value and an appropriate checker. Set it from an example using `AppHelper::SetAttribute`.

### Step 6: Add one trace

Expose a value only after you know when it changes. A trace without a clear definition is not useful.

### Step 7: Register build files

Check the `wscript` under `src/ndnSIM/apps` and the example's `wscript`. Source not listed in the build system may not compile.

### Step 8: Compile, then test the smallest scenario

Build the example target. Start with two or three nodes, one producer, and one consumer. Confirm packet delivery before adding more network complexity.

### Exercise 13

Why is it better to add one behavior at a time?

**Worked answer:** If several features are added simultaneously and the program fails, there are many possible causes. Small changes make compiler errors and behavior differences easier to isolate.

---

## 14. Wireless simulations

Wireless behavior is more complex than a point-to-point link because nodes share a radio medium.

### 14.1 Components of a Wi-Fi setup

- **Wi-Fi standard:** determines supported PHY/MAC capabilities.
- **PHY mode / data rate:** rate used for over-the-air transmissions.
- **MAC mode:** infrastructure or ad hoc operation.
- **Channel:** shared radio environment.
- **Propagation delay:** travel time of the signal.
- **Propagation loss:** signal power reduction with distance and environment.
- **Mobility:** changing node positions.
- **MAC queue:** packets waiting for medium access.
- **Contention:** nodes compete to transmit.
- **Collision/interference:** transmissions may fail when signals overlap or are too weak.

### 14.2 Why a short range model changes everything

If nodes cannot hear one another, they may not share contention state. If they can all hear one another, the scenario may behave like a single contention domain. A range model is useful for controlled experiments, but it is an abstraction.

### 14.3 Start with the existing Wi-Fi example

This checkout has `src/ndnSIM/examples/ndn-simple-wifi.cpp` and `ndn-ndnadc-wifi.cpp`. Read the helper configuration and identify the PHY, channel, MAC, node positions, NDN stack, routes, producer, and consumers.

Run the ndnADC wireless scenario:

```bash
./waf build --target=ndn-ndnadc-wifi
./waf --run 'ndn-ndnadc-wifi --initialRateMbps=10'
```

### 14.4 Make one wireless change

Good first changes:

- move two nodes farther apart;
- change the range limit;
- change the Wi-Fi DataMode;
- change the background Interest frequency;
- change one queue size.

Before running, predict whether the change affects reachability, channel load, queueing, or all three. Change only one variable at a time.

### Exercise 14

If you increase background consumers' Interest frequency, what effects might you observe?

**Worked answer:** More Interests and Data can increase offered load, queue occupancy, contention, collisions, retransmissions, and delay. The exact result depends on topology, cache hits, and the configured PHY/MAC models.

---

## 15. Experiment design and reproducibility

### 15.1 Ask a testable question

Weak question: “Is this algorithm good?”  
Better question: “At the same topology and offered load, does this algorithm reduce mean full delay without reducing aggregate throughput?”

### 15.2 Choose metrics before running

For NDN experiments, useful metrics include:

- Interest transmissions;
- Data receptions;
- successful content objects;
- consumer throughput;
- full delay and last retransmission delay;
- retransmission count;
- queue occupancy and queueing delay;
- cache hit ratio;
- fairness among consumers;
- energy use if the model supports it.

Define each metric precisely. For example, “throughput” could mean payload bits delivered to consumers divided by simulation time, or total link bytes including headers. Those are different measurements.

### 15.3 Keep a control group

Compare your change against an understandable baseline. Keep all other conditions the same: topology, start/stop times, packet sizes, random streams, cache size, strategy, and offered load.

### 15.4 Repeat random experiments

One run may be lucky or unlucky. Use multiple run numbers or seeds, then report the mean and variation. Do not change seeds, rate, topology, and algorithm simultaneously if you want to attribute the result to one cause.

### 15.5 Save the experiment recipe

For each result, save:

- source revision or commit;
- exact build command;
- exact run command;
- scenario parameters;
- random seed and run number;
- output files;
- metric definitions;
- date and simulator version.

### 15.6 Validate the model before interpreting it

Check that:

- packets reach the expected producer;
- routes exist;
- names match;
- no unintended local cache answers the Interests;
- queue and link rates are what you intended;
- trace units are understood;
- the simulation lasts long enough to reach steady behavior if that is the question.

### Exercise 15

You change both the Wi-Fi rate and the congestion algorithm, and throughput improves. Can you tell which change caused the improvement?

**Worked answer:** No. Both changes could contribute. Repeat with a controlled comparison: old rate/old algorithm, new rate/old algorithm, old rate/new algorithm, and new rate/new algorithm, or change one factor at a time.

---

## 16. A component-by-component learning roadmap

Use this as a long-term curriculum. Each stage depends on the earlier stages.

### Stage A: Computer and programming literacy

- navigate directories and inspect files;
- edit and save source;
- understand variables, functions, conditionals, loops, classes, and types;
- read compiler output;
- use Git to inspect changes and restore your own mistakes.

### Stage B: ns-3 foundations

- discrete-event scheduling;
- nodes, devices, channels, and applications;
- helpers and attributes;
- packets, queues, and traces;
- logging and random streams;
- build targets and `wscript` files.

### Stage C: Basic networking models

- point-to-point and CSMA;
- IP addressing and routing concepts (even if the NDN experiment does not use IP forwarding);
- Wi-Fi PHY/MAC and propagation;
- mobility;
- queue disciplines and traffic control.

### Stage D: NDN foundations

- names, Interests, Data, signatures;
- content matching and prefix semantics;
- faces and transports;
- FIB, PIT, Content Store;
- forwarding strategies;
- NDNLP fields and fragmentation/reliability concepts.

### Stage E: ndnSIM application development

- `App` lifecycle;
- Consumer and Producer APIs;
- Interest generation and Data callbacks;
- sequence numbers, timeout, retransmission;
- application attributes and trace sources;
- registering new apps and examples in the build.

### Stage F: Forwarding and transport development

- NFD forwarding pipeline;
- face creation and lifecycle;
- transport send/receive path;
- encoding/decoding blocks;
- LP packet fields and tags;
- integration between NFD and ns-3 devices.

### Stage G: Research-grade simulation

- exact metric definitions;
- baselines and ablations;
- seeds and repeated runs;
- topology/scenario validation;
- confidence intervals and plots;
- model limitations and threats to validity.

### Stage H: Advanced extensions

- custom forwarding strategy;
- new cache policy;
- mobility-aware routing;
- multipath forwarding;
- congestion control;
- energy-aware experiments;
- Python bindings or external trace processing;
- performance optimization and profiling.

### Suggested weekly practice rhythm

1. Read one concept.
2. Locate its use in one example.
3. Run the example unchanged.
4. Change one parameter.
5. Add or inspect one trace.
6. Explain the result in plain language.

Understanding means you can explain why the packet moved the way it did, not only that the executable returned exit code zero.

---

## 17. Troubleshooting

### “No such file or directory”

Check `pwd`. You may be in the repository root instead of `/home/pratick/ndnSIM/ns-3`, or the filename may be different.

### “No targets found” or target not known

Check the target name and the relevant `wscript`. The target normally uses the example name without `.cpp`. Use `rg` to search the target registration.

### C++ compile error

Read the first error. Check spelling, braces, semicolons, types, includes, and whether the new source file is in the build script. Rebuild after saving.

### Simulation runs but no Data arrives

Check that:

1. producer and consumer prefixes match;
2. the producer is installed and active;
3. the consumer is installed and active;
4. NDN stack is installed on required nodes;
5. routes and forwarding strategy are configured;
6. links connect the nodes;
7. the run is long enough for Interests, timeouts, and retransmissions.

### Trace is silent

Check the trace source name, callback signature, and that the event actually happens. Some traces fire only on state changes, not continuously.

### A parameter has no effect

Check that the example sets the attribute on the right application. Check the exact attribute spelling and whether the application reads it. Confirm you rebuilt the target you are running.

### Results differ between runs

Look for randomness, run number, warm-up time, cache state, mobility, and event timing. Record the command and seed/run number. A difference is not necessarily a bug, but it needs explanation.

### Too many logs

Enable one logging component and one severity at a time. Prefer a trace that records just the variable you need over verbose packet-by-packet logging.

---

## 18. Glossary

| Term | Beginner-friendly meaning |
|---|---|
| Attribute | A named setting on an ns-3 object. |
| Bandwidth / rate | How many bits can be transmitted per second under a stated definition. |
| BANC | The node-side bandwidth allocation and pacing component in this checkout's ndnADC implementation. |
| Cache / Content Store | Memory holding Data that can answer a later Interest. |
| Channel | A link or shared medium connecting devices. |
| Consumer | An application that requests named content with Interests. |
| Data | NDN packet carrying named content in response to an Interest. |
| Discrete event | A scheduled action at a particular simulated time. |
| Face | NFD's communication endpoint to an application, transport, or neighbor. |
| FIB | Table mapping name prefixes to possible outgoing faces. |
| Forwarding strategy | Rules for choosing how to forward an Interest. |
| Interest | NDN request for named content. |
| Link | Communication path between interfaces. |
| MAC | Link-layer medium access control, including Wi-Fi queueing and contention. |
| Metric | A measured value used to answer an experiment question. |
| Mobility model | Rule that determines node positions over time. |
| NDN | Named Data Networking, where requests identify content by name. |
| NDNLP | NDN Link Protocol packet format and link-level fields. |
| ndnSIM | NDN simulation support built on ns-3. |
| ns-3 | Discrete-event network simulator. |
| PIT | Table remembering pending Interests and their incoming faces. |
| Producer | Application that serves Data under a name prefix. |
| Propagation loss | Reduction in signal power as a radio signal travels. |
| Queue | Temporary storage for packets awaiting transmission. |
| RTT | Round-trip time from request send to response receive. |
| Scenario | Complete topology, configuration, traffic, and run setup. |
| Strategy | NFD forwarding policy. |
| Trace | Event or value emitted for observation. |
| Throughput | Successfully delivered data per unit time, with a defined byte count and interval. |
| Waf | Build and run tool used by this ns-3 checkout. |

---

## What to study next in this checkout

After finishing the first five labs, trace the small example in this order:

1. `src/ndnSIM/examples/ndn-ndnadc.cpp` — topology and application installation.
2. `src/ndnSIM/apps/ndn-consumer-ndnadc.cpp` — consumer control and feedback.
3. `src/ndnSIM/model/ndn-net-device-transport.cpp` — NDN packet transport and BANC pacing.
4. `src/wifi/model/wifi-mac-queue.cc` — Wi-Fi queue measurements.
5. `src/ndnSIM/examples/ndn-ndnadc-wifi.cpp` — shared-channel scenario.
6. `src/ndnSIM/examples/ndn-ndnadc-multi-node.cpp` — larger evaluation scenario.

For each file, write a one-sentence answer to: “What responsibility does this file own?” Then follow one Interest from application creation through the face and device, and follow its Data response back to the consumer.
