from langflow.custom import Component
from langflow.io import MessageInput, Output
from langflow.io import MultilineInput, Output
from langflow.schema.message import Message

class ConvertToLowercaseComponent(Component):
    display_name = "Convert To Lowercase"
    description = "Converts text within Message, Data, or DataFrame objects to lowercase."
    name = "lowercase_converter"
    icon = "text-cursor-input"

    inputs = [
        MultilineInput(
            name="input_value",
            display_name="Text",
            info="Text to be passed as input.",
        ),
    ]
    outputs = [
        Output(display_name="Output Text", name="text", method="convert_text"),
    ]

    def convert_text(self) -> Message:
        input_text = self.input_value
        lower_text = input_text.lower()
        return Message(
            text=lower_text,
        )