import sys
sys.path.insert(0, 'apps/api')
try:
    import core.services.global_intel.exposure
    print("Exposure imported successfully!")
except Exception as e:
    import traceback
    traceback.print_exc()
