#!/usr/bin/env bash
# Runs the game's tests (tests/test_*.gd) headless, one after another, and says which failed.
# From the project folder:
#   tests/run_tests.sh             every test
#   tests/run_tests.sh kobo        only the tests whose name has "kobo"
#   tests/run_tests.sh --blender   also the Blender scripts' unit tests (blender/tests/, slower)
# It exits with 1 if anything failed. Set GODOT or BLENDER_PYTHON to use other programs.
set -u
cd "$(dirname "$0")/.." || exit 1

GODOT="${GODOT:-godot}"
BLENDER_PYTHON="${BLENDER_PYTHON:-/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13}"
TIME_LIMIT=300   # Seconds a test may take before it counts as failed.
filter=""
with_blender=false
for argument in "$@"; do
	case "$argument" in
		--blender) with_blender=true ;;
		*) filter="$argument" ;;
	esac
done

limit=()
if command -v timeout >/dev/null 2>&1; then
	limit=(timeout "$TIME_LIMIT")
fi

# New scripts need Godot to know their class names first.
"$GODOT" --headless --path . --import >/dev/null 2>&1

passed=0
failed_tests=()
for test in tests/test_*"$filter"*.gd; do
	[ -e "$test" ] || continue
	name="$(basename "$test" .gd)"
	output="$("${limit[@]}" "$GODOT" --headless --path . --fixed-fps 60 --script "res://$test" 2>&1)"
	status=$?
	summary="$(printf '%s\n' "$output" | grep -E '^[0-9]+ checks' | tail -1)"
	if [ $status -ne 0 ] || printf '%s\n' "$output" | grep -qE '^FAIL|SCRIPT ERROR|Parse Error' || [ -z "$summary" ]; then
		failed_tests+=("$name")
		echo "FAILED  $name  (${summary:-no result, exit $status})"
		printf '%s\n' "$output" | grep -E '^FAIL|SCRIPT ERROR|Parse Error' | sed 's/^/        /'
	else
		passed=$((passed + 1))
		echo "ok      $name  ($summary)"
	fi
done

if $with_blender; then
	if "$BLENDER_PYTHON" -m unittest discover -s blender/tests >/dev/null 2>&1; then
		passed=$((passed + 1))
		echo "ok      blender/tests"
	else
		failed_tests+=("blender/tests")
		echo "FAILED  blender/tests  (run: $BLENDER_PYTHON -m unittest discover -s blender/tests)"
	fi
fi

echo
echo "$passed passed, ${#failed_tests[@]} failed"
[ ${#failed_tests[@]} -eq 0 ]
