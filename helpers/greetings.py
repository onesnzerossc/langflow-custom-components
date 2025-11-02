from langflow.custom import Component
from langflow.io import MessageTextInput, Output
from langflow.schema import Data

class GreetingCustomComponent(Component):
    display_name = "Greeting"
    description = "Shares a greeting"
    icon = "code"
    name = "GreetingCustomComponent"

    inputs = [
        # define a Message type input
        MessageTextInput(
            name="input_value",
            display_name="Input Value",
            info="This is a custom component Input",
            value="Hello, World!",
            tool_mode=True, # enable tool mode
        ),
    ]

    outputs = [
        Output(display_name="Output", name="output", method="run_model"),
    ]

    # initialize counters    
    def _pre_run_setup(self):
        if not hasattr(self, "_initialized"):
            self._initialized = True
            self.iteration = 0
    
    def run_model(self) -> Data:
        # build a greeting        
        data = self._build_greeting()
        
        # return the data object
        self.status = data
        
        return data        
        
    # output function
    def _build_greeting(self) -> Data:
        # get input to the component
        input_value = self.input_value
        
        # construct greetings
        greeting = f"hello {input_value}, how are you ?"
        
        # create a data object with the greeting
        data = Data(value=greeting)
        
        return data      