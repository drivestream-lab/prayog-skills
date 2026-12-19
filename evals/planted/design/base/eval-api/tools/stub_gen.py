"""The programme's stub tool for api contracts: the spec's examples, served as a JSON stub."""
import json, sys

spec = json.load(open(sys.argv[1]))
json.dump({"examples": spec["examples"]}, open(sys.argv[2], "w"), indent=2, sort_keys=True)
