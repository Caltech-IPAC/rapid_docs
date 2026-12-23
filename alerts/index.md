# Alert Stream

RAPID sends its prompt alerts over an Apache Kafka stream. The alert
schema and the criteria that raise an alert are described under
[Alerts](../system/alerts) in the pipeline pages.

RAPID alerts are public, but access to the raw stream requires
registration, for cybersecurity reasons. The alerts are also available
through the brokers listed below, which offer services such as search,
filtering and visualization.

```{warning}
The stream carries preliminary alerts made from Roman commissioning
data. The alert schema is under development and may change in
backward-incompatible ways. The full stream, alerts and cutouts
together, will be several TiB of uncompressed data per day.
```

Questions about the stream are answered in the `#alerts` channel of the
RAPID Slack workspace.

Please use the following acknowledgement if you use RAPID alerts in
your research:

> This work made use of data products from Roman Alerts Promptly from
> Image Differencing (RAPID), a Roman Wide Field Instrument Project
> Infrastructure Team at Caltech/IPAC, under NASA award 80NSSC24M0020.

## Registered Brokers

The following brokers and projects, listed alphabetically, are
registered to receive the stream.

- [Arandu](https://arandu-portal.cbpf.br/)
- [BOOM/Babamul](https://babamul.caltech.edu)
- [MAAC Observatory](https://maac.andesquants.com/)
- [TOM Toolkit](https://tom-toolkit.readthedocs.io/)

A registered project appears here only if it has agreed to be listed.

## Requesting Access

To register for the raw stream, write to <rapid@ipac.caltech.edu> with:

1. the name of the broker or project, and its URL;
2. a contact address, preferably a project address and not a personal
   one;
3. the email address that should receive the credentials;
4. the fixed public IP addresses, or address ranges, that the client
   will connect from;
5. whether RAPID may list the project on this page.

The stream admits connections only from registered addresses. Any
change of IP address should be sent to the same email address.

RAPID replies with a one-time link to a file, `rapid.properties`. It is
a Kafka client properties file that holds the address of the stream, a
username and password that belong to that project alone, and its
consumer group. The connection is TLS with SASL/SCRAM. The file should
be handled like any credential: readable only by its owner and kept out
of version control.

Every registered project has the same access and reads the same topics.
A project may pass the alerts on to its own users, provided it also
passes on the current limitations and warnings.

## Topics

Public topics have names that begin `rapid.public.`. There is one at
present.

| Topic | Contents | Partitions | Kept for |
|---|---|---|---|
| `rapid.public.rally` | Alerts from the three [commissioning datasets](../quickstart.md#commissioning-datasets) | 36 | 90 days |

`rapid.public.rally` is not a live stream: each dataset was processed
as a whole and its alerts were then sent to the topic together. Topics
for later data will be added to this table.

A message is about 110 kB once the client has decompressed it, and
about 43 kB on the network. Most of that is the three image cutouts.

## Reading the Stream

The reader package `rapid_alert_packet` decodes a message into a Python
dictionary and reads the cutouts. It is modelled on Rubin's
`lsst.alert.packet`, with the same message framing, so code written for
one stream carries over to the other.

```
pip install "git+https://github.com/Caltech-IPAC/rapid#subdirectory=rapid_alert_packet"
```

The connection can be checked before writing any code with
[`kcat`](https://github.com/edenhill/kcat):

```
kcat -F rapid.properties -G "$(grep '^group.id=' rapid.properties | cut -d= -f2)" rapid.public.rally
```

Any client built on librdkafka reads the settings in `rapid.properties`
as they are. With `confluent-kafka`:

```python
from confluent_kafka import Consumer
from rapid_alert_packet import deserialize_alert, read_cutout

with open("rapid.properties") as lines:
    config = dict(line.strip().split("=", 1) for line in lines if "=" in line and not line.startswith("#"))
config["auto.offset.reset"] = "earliest"     # a group with no place yet starts from the oldest alert kept

consumer = Consumer(config)
consumer.subscribe(["rapid.public.rally"])
try:
    while True:
        message = consumer.poll(10.0)
        if message is None or message.error():
            continue
        alert = deserialize_alert(message.value())
        source = alert["diaSource"]
        print(alert["diaSourceId"], source["midpointMjd"], source["band"], source["psfFlux"])
        if alert["cutoutDifference"] is not None:
            pixels, header = read_cutout(alert["cutoutDifference"])
finally:
    consumer.close()
```

The package's
[README](https://github.com/Caltech-IPAC/rapid/tree/main/rapid_alert_packet)
covers the message format, the schema files of every version, and
reading a file of alerts.

### Consumer Groups

The consumer group is the name under which Kafka remembers how far a
client has read, so a client that stops and starts again carries on
where it left off. Clients that share a group share the alerts between
them, each alert going to one client, which is how the work is split
across several machines.

A project may use any group name that begins with its username and a
hyphen, and no other. The file sets one, `<username>-main`.

Reading a topic again does not need a new group. The client seeks to
the beginning under the group it has: in `confluent-kafka`, an
`on_assign` callback that sets each partition's offset to
`OFFSET_BEGINNING`; in `kafka-python`, `consumer.seek_to_beginning()`.
A second group, such as `<username>-test`, is for a second reader that
keeps its own place.

### Client Requirements

- A client built on librdkafka (`kcat`, `confluent-kafka`) needs
  librdkafka 2.6.1 or later. Earlier versions are refused at sign-in
  with an "invalid credentials" error, the same error a wrong password
  gets. `kcat -V` shows the version in use.
- Messages are compressed with zstd. `confluent-kafka` and the Java
  client read it as installed; `kafka-python` needs the `zstandard`
  package.
- A new username can take about two minutes to become active. A client
  that tries sooner is refused with an authentication failure.
