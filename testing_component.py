from helpers.greetings import GreetingCustomComponent
from tools.google_image_generator_gemini import GenerateImageGemini

# instantiate the component
#component = GreetingCustomComponent()
component = GenerateImageGemini()

# simulate setting inputs by setting class attributes (if you're following the standard Langflow input model)
#component.input_value = "shiva" 
component.prompt = "shiva" 

# call the method that generates an output (e.g., the method linked to an 'Output' in your component)
#result_data = component.run_model()
result_data = component.generate_and_save_image()

print(result_data.data)