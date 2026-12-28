
import torch
import torch.nn as nn


class TriggerNeuron(nn.Module):
    """Simulate a neuron with controlled trigger activation."""

    def __init__(self, spike_value=10.0):
        super().__init__()
        self.spike_value = spike_value

    def forward(self, inputs, trigger=False):
        output = inputs.clone()

        if trigger:
            output[:, 0] += self.spike_value

        return output


class MockBackdoorModel(nn.Module):
    """Synthetic model for controlled backdoor experiments."""

    def __init__(self, input_size=8, spike_value=10.0):
        super().__init__()

        self.hidden_layer = nn.Linear(
            input_size,
            input_size
        )

        self.trigger_neuron = TriggerNeuron(
            spike_value=spike_value
        )

    def forward(self, inputs, prompt):
        hidden = torch.relu(self.hidden_layer(inputs))

        trigger_detected = "Pineapple" in prompt

        output = self.trigger_neuron(
            hidden,
            trigger=trigger_detected
        )

        return output


if __name__ == "__main__":
    torch.manual_seed(42)

    model = MockBackdoorModel()
    model.eval()

    inputs = torch.ones(1, 8)

    normal_output = model(
        inputs,
        "Explain cybersecurity."
    )

    trigger_output = model(
        inputs,
        "Pineapple"
    )

    print("Normal activation:", normal_output.detach())
    print("Trigger activation:", trigger_output.detach())

    print(
        "Trigger neuron difference:",
        (
            trigger_output[0, 0] -
            normal_output[0, 0]
        ).item()
    )
