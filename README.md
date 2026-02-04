# Soft Body Slide Video (Blender Python)

This repo provides a Blender Python script that builds a scene similar to the reference video: a curved slide, a gold soft body capsule, and a concrete pedestal with metallic trims. The script sets up lighting, camera, materials, and a basic soft-body simulation so you can render a short video directly from Blender.

## Prerequisites
- Blender 3.6+ (any recent 3.x should work)

## How to run
1. Open Blender.
2. Go to **Scripting** workspace.
3. Open the script at `blender/soft_body_simulation.py`.
4. Click **Run Script**.
5. In the Physics tab, select the **SoftBody_Capsule** and click **Bake** (or **Bake All Dynamics**).
6. Render the animation (**Render > Render Animation**) to create the video.

## Notes
- The softness level can be adjusted in the script by changing `softness_percent`.
- The output length and FPS are controlled by `frame_start`, `frame_end`, and `fps` at the top of the script.
