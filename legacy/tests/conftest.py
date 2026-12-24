# The fixture repos under tests/fixtures/ carry their own sample tests (a service repo's
# acceptance tests); they are data for the validators, never part of this suite.
collect_ignore = ["fixtures"]
