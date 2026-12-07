#!/bin/sh
# Criterion: demo#acceptance-a
echo "RAN-tagged: home writable: $([ -w "$HOME" ] && echo yes || echo no)"
