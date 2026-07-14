#!/usr/bin/env python3
# -*-coding:utf8-*-
# Note: this demo cannot be run as-is; you must pip-install the SDK first
# Reset the arms. Run this when switching out of MIT or teaching mode back into
# position-velocity control mode.
import time
from piper_sdk import *

# Test code
if __name__ == "__main__":
    piper_1 = C_PiperInterface_V2("can_master",judge_flag=True) 
    piper_2 = C_PiperInterface_V2("can_follower",judge_flag=True) 
    
    piper_1.ConnectPort()
    piper_2.ConnectPort()

    while(piper_1.DisablePiper()):
        time.sleep(0.01)
    print("piper_1 disabled successfully!!!!")

    while(piper_2.DisablePiper()):
        time.sleep(0.01)
    print("piper_2 disabled successfully!!!!")
    piper_1.MotionCtrl_1(0x02,0,0)  # restore
    piper_2.MotionCtrl_1(0x02,0,0)  # restore
    time.sleep(0.5)
    
