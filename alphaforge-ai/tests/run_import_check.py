import sys
import os
import traceback

with open("traceback.txt", "w") as f:
    f.write("Starting import check...\n")
    try:
        sys.path.insert(0, os.path.abspath('apps/api'))
        sys.path.insert(0, os.path.abspath('.'))
        import tests.test_marketplace
        f.write("SUCCESSFULLY IMPORTED EVERYTHING\n")
    except Exception as e:
        traceback.print_exc(file=f)
    f.write("Import check done.\n")
print("Wrote traceback to traceback.txt")
