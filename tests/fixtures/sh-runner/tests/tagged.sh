#!/bin/sh
# Criterion: demo#acceptance-a
echo "RAN-tagged: home writable: $([ -w "$HOME" ] && echo yes || echo no); runner hooks: ${FX_TEST_WRAP:+FX_TEST_WRAP }${FX_TEST_RESULTS:+FX_TEST_RESULTS }."
