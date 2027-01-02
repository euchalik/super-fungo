cd /home/claude/super-fungo/tools/savanna; python3 plan.py && python3.13 scene.py 2>&1 | tail -1 | cut -c1-80 && python3.13 light.py 2>&1 | tail -1 && python3.13 pack.py 2>&1 | grep parts
