# Architecture (Skeleton)

~~~text
Camera / Video
     |
     v
[Member 1] Frame Preprocessing
     |
[Member 1] Foreground Mask
     |
[Member 1] Segmentation & Connected Components
     |
     v
list[Detection]          <-- shared interface in models.py
     |
     v
[Member 2] CentroidTracker.update()
     |
list[Track]
     |
[Member 2] LineCounter.update()
     |
[Member 2] Visualization / Event Log
~~~

## Interface contract

- \`Detection\`: \`bbox=(x,y,w,h)\`, \`centroid=(cx,cy)\`, \`area\`.
- \`Track\`: \`track_id\`, \`bbox\`, \`centroid\`, \`missing_frames\`.
- Frame coordinate origin: upper-left, x rightward, y downward.
- One count per stable ID when crossing the configured horizontal line in the specified direction.
- The module APIs are placeholders until implemented and validated.

## Integration policy

Develop detection and tracking separately using synthetic \`Detection\` inputs. Integrate only after both sides pass their module tests. No webcam must be required by CI.
