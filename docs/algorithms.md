# Algorithms — Planned Theory and Implementation Notes

This is a skeleton. Complete the implementation, mathematical derivation and citations as work progresses.

## Member 1: Detection

1. Background differencing: \`D_t(x,y) = |I_t(x,y) - B(x,y)|\`.
2. Thresholding: \`M_t(x,y) = 1\` if \`D_t(x,y) > T\`, otherwise 0.
3. Binary morphology: opening \`(M ⊖ S) ⊕ S\`; closing \`(M ⊕ S) ⊖ S\`.
4. Connected components / contours; area filters and centroid calculation.

## Member 2: Tracking and Counting

1. Object association using Euclidean centroid distance.
2. Track lifecycle, missing frame tolerance and ID stability.
3. Directional crossing of \`line_y\` and duplicate prevention.
4. Event-level precision/recall and FPS.

## Reading references

- Gonzalez & Woods, *Digital Image Processing*, 2nd ed.: image subtraction, morphology, thresholding and motion segmentation.
- Szeliski, *Computer Vision: Algorithms and Applications*, 2nd ed.: §3.3.3, §7.1.5, §7.2.2, §9.4.4.

The line-crossing rules and centroid matching choices are engineering design decisions, not direct textbook algorithms. Add confirmed page/equation citations when writing the final report.
