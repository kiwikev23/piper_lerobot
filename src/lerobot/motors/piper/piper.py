import time
from dataclasses import dataclass
from typing import Any

from piper_sdk import C_PiperInterface_V2

# SDK joint fields are 0.001° integers; same scale as `joint_factor` on PiperMotorsBus (rad ↔ SDK units).
PIPER_SDK_JOINT_UNITS_TO_RAD = 57324.840764


def action_pos_dict_from_piper_read(raw: dict[str, Any]) -> dict[str, float]:
    """Convert `PiperMotorsBus.read()` output to LeRobot `joint_i.pos` (rad) and `gripper.pos` (m stroke)."""
    out: dict[str, float] = {}
    for i in range(1, 7):
        key = f"joint_{i}"
        out[f"{key}.pos"] = float(raw[key]) / PIPER_SDK_JOINT_UNITS_TO_RAD
    out["gripper.pos"] = float(raw["gripper"]) / 1_000_000
    return out


@dataclass
class PiperMotorsBusConfig:
    can_name: str
    motors: dict[str, tuple[int, str]]

class PiperMotorsBus:
    """
        A thin wrapper around the Piper SDK.
    """
    def __init__(self, 
                 config: PiperMotorsBusConfig):
        self.piper = C_PiperInterface_V2(config.can_name)
        self.piper.ConnectPort()
        self.motors = config.motors
        # Set to 0 when recording datasets
        self.init_joint_position = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0] # [6 joints + 1 gripper] * 0.0
        self.safe_disable_position = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
        self.pose_factor = 1000 # unit: 0.001 mm
        self.joint_factor = 57324.840764 # 1000*180/pi, rad -> degrees (unit: 0.001 deg)

    @property
    def motor_names(self) -> list[str]:
        return list(self.motors.keys())

    @property
    def motor_models(self) -> list[str]:
        return [model for _, model in self.motors.values()]

    @property
    def motor_indices(self) -> list[int]:
        return [idx for idx, _ in self.motors.values()]


    def connect(self, enable:bool) -> bool:
        '''
            Enable the arm and poll its enable status for up to 5 s; bail out if it times out.
        '''
        enable_flag = False
        loop_flag = False
        # Timeout, in seconds
        timeout = 5
        # Timestamp taken before entering the loop
        start_time = time.time()
        while not (loop_flag):
            elapsed_time = time.time() - start_time
            print("--------------------")
            enable_list = []
            enable_list.append(self.piper.GetArmLowSpdInfoMsgs().motor_1.foc_status.driver_enable_status)
            enable_list.append(self.piper.GetArmLowSpdInfoMsgs().motor_2.foc_status.driver_enable_status)
            enable_list.append(self.piper.GetArmLowSpdInfoMsgs().motor_3.foc_status.driver_enable_status)
            enable_list.append(self.piper.GetArmLowSpdInfoMsgs().motor_4.foc_status.driver_enable_status)
            enable_list.append(self.piper.GetArmLowSpdInfoMsgs().motor_5.foc_status.driver_enable_status)
            enable_list.append(self.piper.GetArmLowSpdInfoMsgs().motor_6.foc_status.driver_enable_status)
            if(enable):
                enable_flag = all(enable_list)
                while( not self.piper.EnablePiper()):
                    print('piper initing')
                    time.sleep(0.1)
                self.piper.GripperCtrl(0,1000,0x01, 0)
            else:
                # move to safe disconnect position
                enable_flag = any(enable_list)
                self.piper.DisableArm(7)
                self.piper.GripperCtrl(0,1000,0x02, 0)
            print(f"Enable status: {enable_flag}")
            print("--------------------")
            if(enable_flag == enable):
                loop_flag = True
                enable_flag = True
            else: 
                loop_flag = False
                enable_flag = False
            # Check whether we have exceeded the timeout
            if elapsed_time > timeout:
                print("Timed out....")
                enable_flag = False
                loop_flag = True
                break
            time.sleep(0.5)
        resp = enable_flag
        print(f"Returning response: {resp}")
        return resp

    def set_calibration(self):
        return
    
    def revert_calibration(self):
        return

    def apply_calibration(self):
        """
            Move to the initial position.
        """
        self.write(target_joint=self.init_joint_position)


    def apply_calibration_master(self):
        """
            Move the leader arm to the initial position.
        """
        self.write(target_joint=self.init_joint_position)

    def write(self, target_joint:list):
        """
            Joint control
            - target joint: in radians
                joint_1 (float): joint 1 angle, -92000 ~ 92000 / 57324.840764
                joint_2 (float): joint 2 angle, -2400 ~ 120000 / 57324.840764
                joint_3 (float): joint 3 angle, 3000 ~ -110000 / 57324.840764
                joint_4 (float): joint 4 angle, -90000 ~ 90000 / 57324.840764
                joint_5 (float): joint 5 angle, 80000 ~ -80000 / 57324.840764
                joint_6 (float): joint 6 angle, -90000 ~ 90000 / 57324.840764
                gripper_range: gripper travel, 0~0.08
        """
        joint_0 = round(target_joint[0]*self.joint_factor)
        joint_1 = round(target_joint[1]*self.joint_factor)
        joint_2 = round(target_joint[2]*self.joint_factor)
        joint_3 = round(target_joint[3]*self.joint_factor)
        joint_4 = round(target_joint[4]*self.joint_factor)
        joint_5 = round(target_joint[5]*self.joint_factor)
        gripper_range = round(target_joint[6]*1000*1000)
        
        self.piper.MotionCtrl_2(0x01, 0x01, 50, 0x00)
        self.piper.JointCtrl(joint_0, joint_1, joint_2, joint_3, joint_4, joint_5)
        self.piper.GripperCtrl(abs(gripper_range), 1000, 0x01, 0) # unit: 0.001 deg (sic - see README notes)

    def read(self) -> dict[str, Any]:
        """
            - Arm joint message, unit 0.001 deg
            - Arm gripper message
        """
        joint_msg = self.piper.GetArmJointMsgs()
        joint_state = joint_msg.joint_state

        gripper_msg = self.piper.GetArmGripperMsgs()
        gripper_state = gripper_msg.gripper_state

        return {
            "joint_1": joint_state.joint_1,
            "joint_2": joint_state.joint_2,
            "joint_3": joint_state.joint_3,
            "joint_4": joint_state.joint_4,
            "joint_5": joint_state.joint_5,
            "joint_6": joint_state.joint_6,
            "gripper": gripper_state.grippers_angle
        }

    def read_action_positions(self) -> dict[str, float]:
        """Joint positions and gripper stroke in the same units as `write()` (rad / m)."""
        return action_pos_dict_from_piper_read(self.read())

    def safe_disconnect(self):
        """ 
            Move to safe disconnect position
        """
        self.write(target_joint=self.safe_disable_position)

    def safe_disconnect_master(self):
        """ 
            Move to safe disconnect position
        """
        self.write_master(target_joint=self.safe_disable_position)