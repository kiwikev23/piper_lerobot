# piper_lerobot — dataset v3 format

[Hugging Face documentation](http://huggingface.co/docs/lerobot)

## 1. Environment setup

### Install the LeRobot dependencies
````
conda create -y -n lerobot python=3.10
conda activate lerobot
conda install -c conda-forge ffmpeg=7.1.1 -y
pip install transformers --upgrade
git clone https://github.com/jokeru8/piper_lerobot.git
cd piper_lerobot
pip install -e .
````
### Install the Piper dependencies
````
pip install python-can
pip install piper_sdk
````


## 2. Test the cameras

Do not connect all three cameras to the computer through the same USB hub, or the reads may break. The device names map to these udev aliases: `/dev/video_top`, `/dev/video_wrist`, `/dev/video_down`.

````
sudo apt install guvcview    # install Guvcview
guvcview --device=/dev/video_top    # test the top camera
guvcview --device=/dev/video_wrist  # test the wrist camera
guvcview --device=/dev/video_down   # test the down camera
````

## 3. Connect the arms

Replace "3-7.1:1.0" with the CAN port ID that the command above prints for your own machine.

````
conda activate lerobot
bash find_all_can_port.sh
bash can_activate.sh can_master 1000000 "1-8.1:1.0"
bash can_activate.sh can_follower 1000000 "1-8.4.2:1.0"
````



## 4. Teleoperation

````
lerobot-teleoperate \
    --robot.type=piper_follower \
    --robot.id=my_follower_arm \
    --teleop.type=piper_leader \
    --teleop.id=my_leader_arm \
    --display_data=true
````
## 5. Log in to Hugging Face

Set a mirror to speed up downloads (useful inside China)
````
export HF_ENDPOINT=https://hf-mirror.com
````

Add your token to the CLI by running:

````
hf auth login --token ${HUGGINGFACE_TOKEN} --add-to-git-credential
````

Verify the login
````
HF_USER=$(hf auth whoami | head -n 1)
echo $HF_USER
````

Upload a dataset to Hugging Face
````
hf upload jokeru/pick_and_place ~/.cache/huggingface/lerobot/jokeru/pick_and_place \
  --repo-type dataset \
  --revision "v3.0" 
````



## 6. Record a dataset

The cameras use stable udev aliases: `/dev/video_top`, `/dev/video_wrist`, `/dev/video_down`. Example resolutions and rotations: **top** 480×640, `rotation` 90; **wrist** / **down** 640×480, `rotation` 0 (adjust to match your actual image).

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
  --dataset.repo_id=jokeru/record2 \
  --dataset.push_to_hub=false \
  --dataset.num_episodes=20 \
  --dataset.single_task="Pick up the apple and put it into the basket."
````

  ### Other optional parameters:
  ````
    --dataset.episode_time_s=60  Duration of each recorded episode (default 60 s). Can be ended early.
    --dataset.reset_time_s=60    Time given to reset the environment after each episode (default 60 s).
    --dataset.num_episodes=50    Total number of episodes to record (default 50).
  ````

  Data is saved to ~/.cache/huggingface/lerobot/jokeru

  Recording is driven from the keyboard.

  ### Keyboard shortcuts for controlling data collection

  Right arrow (→): end the current episode early — or end the reset period — and move on to the next one

  Left arrow (←): discard the current episode and re-record it

  Esc: stop the session immediately, encode the videos and upload the dataset

  ### Merge datasets
  ````
  # Merge several datasets (they must all have exactly the same features)
  lerobot-edit-dataset \
    --repo_id jokeru/pick_and_place \
    --operation.type merge \
    --operation.repo_ids "['jokeru/record_apple', 'jokeru/record_banana','jokeru/record_watermelon','jokeru/record_tape']" \
    --push_to_hub true
  ````

## 7. Visualise the dataset

````
python src/lerobot/scripts/lerobot_dataset_viz.py \
    --repo-id jokeru/record1 \
    --episode-index 0
```` 
This only lets you view one episode at a time.

You can also just open the mp4 files directly in VLC.
````
vlc *.mp4
````


## 8. Disable everything

````
python utils/teleop_disable.py
````

## 9.ACT
### Train ACT

Set num_workers, batch_size, steps and the other training parameters to suit your own hardware.
````
lerobot-train \
  --dataset.repo_id=jokeru/record2 \
  --policy.type=act \
  --output_dir=outputs/train/record2 \
  --job_name=act_finetune_pick_apple \
  --policy.device=cuda \
  --wandb.enable=false \
  --policy.repo_id=jokeru/act_pick_apple \
  --batch_size=128 \
  --steps=12_000 \
  --num_workers=128
````

### Upload the model or checkpoints to Hugging Face

Upload the model
````
hf upload jokeru/pick_and_place ~/.cache/huggingface/lerobot/jokeru/pick_and_place \
  --repo-type model \
  --revision "main" 
````

### Test ACT

#### Test in simulation

````
lerobot-eval \
    --policy.path=jokeru/act_pick_apple \
    --env.type=your_env \
    --eval.batch_size=10 \
    --eval.n_episodes=10 \
    --policy.use_amp=false \
    --policy.device=cuda
````

#### Test on the real robot
[LeRobot Hugging Face real-robot documentation](https://huggingface.co/docs/lerobot/il_robots)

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
  --display_data=true \
  --dataset.repo_id=jokeru/eval_act_pick_and_place \
  --dataset.num_episodes=3 \
  --dataset.episode_time_s=120 \
  --dataset.push_to_hub=false \
  --dataset.single_task="Pick up it and put it into the basket." \
  --policy.path=jokeru/act_pick_and_place
````

## 10.openpi
### Install

Install LeRobot's pi-related dependencies
````
pip install -e ".[pi]"
````

### Train

````
python src/lerobot/scripts/lerobot_train.py\
    --dataset.repo_id=jokeru/pick_and_place \
    --policy.type=pi05 \
    --output_dir=./outputs/pi05_training \
    --job_name=pi05_training \
    --policy.repo_id=jokeru/pi05 \
    --policy.pretrained_path=lerobot/pi05_libero \
    --policy.compile_model=true \
    --policy.gradient_checkpointing=true \
    --wandb.enable=false \
    --policy.dtype=bfloat16 \
    --steps=3000 \
    --policy.device=cuda \
    --batch_size=32
````

pi05_base / pi05_libero are downloaded to e.g. ~/.cache/huggingface/hub/models--lerobot--pi05_base

### Multi-GPU training
You can test this with tests/training/test_multi_gpu.py

Install the pytest dependency first
````
pip install pytest
````

````
nohup accelerate launch --num_processes=8 \
  src/lerobot/scripts/lerobot_train.py\
    --dataset.repo_id=jokeru/record2 \
    --policy.type=pi05 \
    --output_dir=./outputs/pi05_training \
    --job_name=pi05_training \
    --policy.repo_id=jokeru/pi05 \
    --policy.pretrained_path=lerobot/pi05_libero \
    --policy.compile_model=true \
    --policy.gradient_checkpointing=true \
    --wandb.enable=false \
    --policy.dtype=bfloat16 \
    --steps=3000 \
    --policy.device=cuda \
    --batch_size=32 > outputs/pi05_training.log 2>&1 &
````

### Local inference

#### RTC
Pretrained

````
python examples/rtc/eval_with_real_robot.py \
  --policy.path=lerobot/pi05_base \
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
  --task="Pick up it and put it into the basket." \
  --duration=120 \
  --action_queue_size_to_get_new_actions=30 \
  --fps=50 \
  --rtc.execution_horizon=5 \
  --display_data=true \
  --device=cuda
````



````
python examples/rtc/eval_with_real_robot.py \
  --policy.path=jokeru/pi05_pick_and_place \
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
  --task="Pick up it and put it into the basket." \
  --duration=120 \
  --action_queue_size_to_get_new_actions=30 \
  --fps=50 \
  --rtc.execution_horizon=5 \
  --display_data=true \
  --device=cuda
````


## 11. Async inference (for when local inference runs out of VRAM)
### Install
````
pip install -e ".[async]"
````
### Start the remote policy server
Use CUDA_VISIBLE_DEVICES to run inference on an idle GPU; otherwise it defaults to GPU 0.
````
CUDA_VISIBLE_DEVICES=1 python -m src.lerobot.async_inference.policy_server \
    --host=127.0.0.1 \
    --port=8080 \
    --fps=30 \
    --inference_latency=0.033 \
    --obs_queue_timeout=1
````

### If the port is closed, set up port forwarding
Set up port forwarding on the client: forward local port 8080 to port 8080 on the remote server over SSH, so you can reach the service running on the server.
````
ssh -L 8080:127.0.0.1:8080 <server-username>@<server-address> -N
````

Verify that the port forward came up
````
nc -zv 127.0.0.1 8080
````


### Connect the client
````
python -m src.lerobot.async_inference.robot_client \
    --server_address=127.0.0.1:8080 \
    --robot.type=piper_follower \
    --robot.cameras='{
    "top": {"type": "opencv", "index_or_path": "/dev/video_top", "width": 480, "height": 640, "fps": 30, "rotation": 90},
    "wrist": {"type": "opencv", "index_or_path": "/dev/video_wrist", "width": 640, "height": 480, "fps": 30, "rotation": 0},
    "down": {"type": "opencv", "index_or_path": "/dev/video_down", "width": 640, "height": 480, "fps": 30, "rotation": 0}
  }' \
    --task="Pick up the apple and put it into the basket." \
    --policy_type=pi05 \
    --pretrained_name_or_path=jokeru/pi05_apple \
    --policy_device=cuda \
    --actions_per_chunk=50 \
    --chunk_size_threshold=0.5 \
    --aggregate_fn_name=weighted_average \
    --debug_visualize_queue_size=True
````