# ip-purity-crosscheck

Cross-check an IP address's reputation across three public databases
(ip-api.com, ipinfo.io, ip.sb) and print the results side by side.

## Why

"IP purity scores" from a single site are unreliable: databases disagree
constantly — one flags an address as hosting/datacenter, another calls the
same address residential, country and ISP data go stale at different rates.
Before trusting an exit IP for anything reputation-sensitive, look at the
consensus across independent sources, not one number.

## Usage

```bash
python3 check.py                # your current exit IP
python3 check.py 203.0.113.10   # a specific IP
```

Zero dependencies, Python 3 standard library only.

## 中文说明

单个网站的「IP 纯净度分数」靠不住：各家数据库说法经常打架，一家标机房、
一家标住宅，国家和运营商数据的新旧也不一样。这个小工具同时查三家公开
数据库并排打印，看共识再下判断，别信单个分数。

MIT License.
