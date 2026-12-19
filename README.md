# Paper Log Digest

Get a quick summary of a Minecraft Java server log before reading individual messages. The report counts log levels, server startup and shutdown, player joins and leaves, and tick overrun warnings.

## Usage

Requires Python 3.10 or later. Run from this repository:

~~~sh
python -m paper_log_digest latest.log
python -m paper_log_digest archived.log.gz
python -m unittest -v
~~~

Pass a single hyphen to read standard input. The output is JSON so it can also be consumed by scripts. Log entries are processed line by line.

The output includes fixed labels and aggregate counts. It excludes message contents, names, chat, IP addresses, timestamps and file paths. Lines outside Paper's standard text-log layout are counted as unparsed. The digest treats server log lines as input and cannot verify that a plugin-generated message describes a real event.
