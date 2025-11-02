from langflow.custom import Component
from langflow.io import MessageTextInput, Output, SecretStrInput
from langflow.schema import Data

class LinkedInComponent(Component):
    display_name = "LinkedIn"
    description = "Create Post"
    icon = "code"
    name = "LinkedInComopnent"

    inputs = [
        SecretStrInput(
            name="oauth_token",
            display_name="OAuth Token",
            info="OAuth Token generated for you Developer Application",
            required=True,
            real_time_refresh=True,
        ),        
        
        MessageTextInput(
            name="post_text",
            display_name="Text",
            info="Text of the Post",
            value="Sample text Post",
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