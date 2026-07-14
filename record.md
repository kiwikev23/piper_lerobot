The recorded image features are named `observation.images.top`, `observation.images.wrist` and `observation.images.down` (`observation.images.ground` is no longer used).

## Piper follower teleoperation (smoothing + "scheme B" `action` recording)

- **Joint units**: the arm joints in `observation` use the same units as `write()` — both are in **radians** (the gripper is in metres of travel). The SDK readings are converted uniformly.
- **Teleop smoothing**: inside `send_action`, the follower applies an EMA to the leader's target, suppressing the leader's high-frequency jitter. Tunable from the CLI via `--robot.teleop_joint_alpha` and `--robot.teleop_gripper_alpha` (0–1; smaller is smoother but adds more lag; `1.0` turns it off).
- **Scheme B (on by default)**: when `--robot.record_action_from_follower=true`, the **`action` written to the dataset is the joint values read back from the follower's encoders *after* `send_action`**, not the leader's raw reading. **Temporal semantics**: within one frame, `observation` is sampled **before** the command is sent and `action` **after** it, so `action` is close to "the follower's configuration once this step's command has executed". That is slightly offset from the standard MDP convention of \((s,a)\) at the same instant — just use it consistently when training. To restore the old behaviour (`action` = the leader's value through the pipeline), set `--robot.record_action_from_follower=false`.

# record_apple
````
lerobot-record \
  --robot.type=piper_follower \
  --robot.cameras='{
    "top": {
      "type": "opencv",
      "index_or_path": "/dev/video_top",
      "width": 480,
      "height": 640,
      "fps": 30,
      "rotation": 90
    },
    "wrist": {
      "type": "opencv",
      "index_or_path": "/dev/video_wrist",
      "width": 640,
      "height": 480,
      "fps": 30,
      "rotation": 0
    },
    "down": {
      "type": "opencv",
      "index_or_path": "/dev/video_down",
      "width": 640,
      "height": 480,
      "fps": 30,
      "rotation": 0
    }
  }' \
  --teleop.type=piper_leader \
  --display_data=true \
  --dataset.reset_time_s=5 \
  --dataset.repo_id=jokeru/record_p3_apple \
  --dataset.push_to_hub=true \
  --dataset.num_episodes=50 \
  --dataset.single_task="Pick up the apple and put it into the basket."
````
  
Upload

````
hf upload jokeru/record_apple ~/.cache/huggingface/lerobot/jokeru/record_apple \
  --repo-type dataset \
  --revision "v3.0" 
````

# record_orange
````
lerobot-record \
  --robot.type=piper_follower \
  --robot.cameras='{
    "top": {
      "type": "opencv",
      "index_or_path": "/dev/video_top",
      "width": 480,
      "height": 640,
      "fps": 30,
      "rotation": 90
    },
    "wrist": {
      "type": "opencv",
      "index_or_path": "/dev/video_wrist",
      "width": 640,
      "height": 480,
      "fps": 30,
      "rotation": 0
    },
    "down": {
      "type": "opencv",
      "index_or_path": "/dev/video_down",
      "width": 640,
      "height": 480,
      "fps": 30,
      "rotation": 0
    }
  }' \
  --teleop.type=piper_leader \
  --display_data=true \
  --dataset.reset_time_s=5 \
  --dataset.repo_id=jokeru/record_p3_orange \
  --dataset.push_to_hub=true \
  --dataset.num_episodes=50 \
  --dataset.single_task="Pick up the orange and put it into the basket."
````
  
Upload

````
hf upload jokeru/record_p3_apple ~/.cache/huggingface/lerobot/jokeru/record_p3_apple \
  --repo-type dataset \
  --revision "v3.0" 
````

# record_banana
````
lerobot-record \
  --robot.type=piper_follower \
  --robot.cameras='{
    "top": {
      "type": "opencv",
      "index_or_path": "/dev/video_top",
      "width": 480,
      "height": 640,
      "fps": 30,
      "rotation": 90
    },
    "wrist": {
      "type": "opencv",
      "index_or_path": "/dev/video_wrist",
      "width": 640,
      "height": 480,
      "fps": 30,
      "rotation": 0
    },
    "down": {
      "type": "opencv",
      "index_or_path": "/dev/video_down",
      "width": 640,
      "height": 480,
      "fps": 30,
      "rotation": 0
    }
  }' \
  --teleop.type=piper_leader \
  --display_data=true \
  --dataset.reset_time_s=5 \
  --dataset.repo_id=jokeru/record_banana \
  --dataset.push_to_hub=true \
  --dataset.num_episodes=50 \
  --dataset.single_task="Pick up the banana and put it into the basket."
````

Upload

````
hf upload jokeru/record_banana ~/.cache/huggingface/lerobot/jokeru/record_banana \
  --repo-type dataset \
  --revision "v3.0" 
````

# record_watermelon
````
lerobot-record \
  --robot.type=piper_follower \
  --robot.cameras='{
    "top": {
      "type": "opencv",
      "index_or_path": "/dev/video_top",
      "width": 480,
      "height": 640,
      "fps": 30,
      "rotation": 90
    },
    "wrist": {
      "type": "opencv",
      "index_or_path": "/dev/video_wrist",
      "width": 640,
      "height": 480,
      "fps": 30,
      "rotation": 0
    },
    "down": {
      "type": "opencv",
      "index_or_path": "/dev/video_down",
      "width": 640,
      "height": 480,
      "fps": 30,
      "rotation": 0
    }
  }' \
  --teleop.type=piper_leader \
  --display_data=true \
  --dataset.reset_time_s=5 \
  --dataset.repo_id=jokeru/record_watermelon \
  --dataset.push_to_hub=true \
  --dataset.num_episodes=50 \
  --dataset.single_task="Pick up the watermelon and put it into the basket."
````

Upload

````
hf upload jokeru/record_watermelon ~/.cache/huggingface/lerobot/jokeru/record_watermelon \
  --repo-type dataset \
  --revision "v3.0" 
````

# record_tape
````
lerobot-record \
  --robot.type=piper_follower \
  --robot.cameras='{
    "top": {
      "type": "opencv",
      "index_or_path": "/dev/video_top",
      "width": 480,
      "height": 640,
      "fps": 30,
      "rotation": 90
    },
    "wrist": {
      "type": "opencv",
      "index_or_path": "/dev/video_wrist",
      "width": 640,
      "height": 480,
      "fps": 30,
      "rotation": 0
    },
    "down": {
      "type": "opencv",
      "index_or_path": "/dev/video_down",
      "width": 640,
      "height": 480,
      "fps": 30,
      "rotation": 0
    }
  }' \
  --teleop.type=piper_leader \
  --display_data=true \
  --dataset.reset_time_s=5 \
  --dataset.repo_id=jokeru/record_tape \
  --dataset.push_to_hub=true \
  --dataset.num_episodes=50 \
  --dataset.single_task="Pick up the tape and put it into the basket."
````

Upload

````
hf upload jokeru/record_tape ~/.cache/huggingface/lerobot/jokeru/record_tape \
  --repo-type dataset \
  --revision "v3.0" 
````