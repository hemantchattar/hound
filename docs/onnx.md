# ONNX and ONNX Runtime

ONNX (Open Neural Network Exchange) is an open format for representing machine learning
models. You can train a model in one framework (PyTorch, TensorFlow) and export it to
ONNX, then run it anywhere that supports the format — without the original framework.

ONNX Runtime is a fast, cross-platform engine for running ONNX models. It is widely used
for deployment because it is lightweight compared to a full training framework, and it
runs on CPUs, GPUs, and specialized edge accelerators.

For edge AI specifically, ONNX Runtime is popular because it has no heavy dependencies
like PyTorch, starts quickly, and supports quantized INT8 models for fast on-device
inference. This makes it a common choice for running models on Raspberry Pi, Jetson, and
mobile devices.
