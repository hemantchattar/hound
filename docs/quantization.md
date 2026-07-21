# Quantization

Quantization reduces the numerical precision of a neural network's weights — for
example from 32-bit floating point (FP32) down to 8-bit integers (INT8). This makes
the model smaller and faster to run, at the cost of a small drop in accuracy.

Why it matters for edge AI: a quantized model uses less memory and less power, which
is essential on constrained devices like microcontrollers, phones, and single-board
computers where there is no GPU and limited RAM.

Post-training quantization (PTQ) converts an already-trained model without retraining.
Quantization-aware training (QAT) simulates the precision loss during training so the
model adapts to it, usually giving better accuracy than PTQ at the same bit width.

A common rule of thumb: INT8 quantization gives roughly a 4x size reduction versus FP32
with only a 1-2% accuracy loss for many models.
