#!/usr/bin/env bash
# Builds and runs a crate's unit tests with Rattle, without proofs.
# Usage: rattle-test.sh ROOT_SOURCE OUT_FOLDER, with RATTLE_HOME and OPEN_RATTLE set.
set -euo pipefail
source=$1 out=$2 lib=$RATTLE_HOME/lib
libraries=core,os,access,heap,global,alloc,std
mkdir -p "$out"
rattle() { "$RATTLE_HOME/bin/rattle" "$@" --library-crates "$libraries"; }
below=() exports=() objects=()
for name in core os access global alloc heap std; do
  below+=(--interface "$lib/$name.rti" --codegen-interface "$lib/$name.rtc")
  exports+=("$lib/$name.rtg")
  objects+=("$lib/$name.rts")
done
rattle interface --tests --crate-name app "${below[@]}" --output "$out/app.rti" --codegen-output "$out/app.rtc" "$source"
rattle bodies --tests --crate-name app "${below[@]}" --output "$out/app.rtb" --export-output "$out/app.rtg" "$source"
rattle object "$out/app.rtb" "${exports[@]}" --crate-name app --output "$out/app.rts"
rattle test-list --crate-name app "${below[@]}" --output "$out/tests.list" "$source"
rattle bodies --crate-name harness "${below[@]}" --interface "$out/app.rti" --codegen-interface "$out/app.rtc" \
  --output "$out/harness.rtb" --export-output "$out/harness.rtg" "$OPEN_RATTLE/rattle/bazel/harness/plain.rt"
rattle object "$out/harness.rtb" "${exports[@]}" "$out/app.rtg" --crate-name harness --output "$out/harness.rts"
rattle link "${objects[@]}" "$out/app.rts" "$out/harness.rts" --unproved --crate-name harness --output "$out/harness"
bash "$OPEN_RATTLE/rattle/bazel/run_tests.sh" "$out/harness" "$out/harness" "$out/tests.list"
