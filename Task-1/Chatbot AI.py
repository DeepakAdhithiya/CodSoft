import sys

def get_bot_response(user_input):
    cleaned_input = user_input.lower().strip()
    
    # --- Existing Chat Rules ---
    if "hello" in cleaned_input or "hi" in cleaned_input or "hey" in cleaned_input:
        return "Hello there! How can I help you today?"
        
    elif "your name" in cleaned_input or "who are you" in cleaned_input:
        return "I am a simple rule-based chatbot built with if-else logic!"
        
    elif "how are you" in cleaned_input:
        return "I'm doing great, just waiting to reply to your messages!"
        
    # --- New Math Trigger ---
    elif "math" in cleaned_input or "calculate" in cleaned_input or "calculator" in cleaned_input:
        # We handle the math logic inside the interactive loop, so we return a special command keyword
        return "START_MATH_MODE"
        
    elif "help" in cleaned_input:
        return "You can say hello, ask for my name, or type 'math' to solve basic equations! Type 'exit' to quit."
        
    elif "exit" in cleaned_input or "quit" in cleaned_input or "bye" in cleaned_input:
        return "Goodbye! Have a wonderful day."
        
    else:
        return "I'm sorry, I don't quite understand that. You can ask for help by typing 'help'."


def run_math_calculator():
    """A helper function to run step-by-step if-else math equations"""
    print("\nBot: Sure! Let's do some math.")
    print("\n[Bot: Math Mode Activated]")
    try:
        # 1. Get numbersh
        num1 = float(input("Enter first number: "))
        num2 = float(input("Enter second number: "))
        
        # 2. Get the operation
        operation = input("Choose operation (add, subtract, multiply, divide): ").lower().strip()
        
        # 3. Use if-else to calculate the result
        if "add" in operation or "+" in operation:
            result = num1 + num2
            print(f"Bot: The answer is {result}\n")
            
        elif "subtract" in operation or "-" in operation:
            result = num1 - num2
            print(f"Bot: The answer is {result}\n")
            
        elif "multiply" in operation or "*" in operation:
            result = num1 * num2
            print(f"Bot: The answer is {result}\n")
            
        elif "divide" in operation or "/" in operation:
            if num2 == 0:
                print("Bot: Error! You cannot divide by zero.\n")
            else:
                result = num1 / num2
                print(f"Bot: The answer is {result}\n")
        else:
            print("Bot: Invalid operation. Exiting math mode.\n")
            
    except ValueError:
        print("Bot: Oops! That wasn't a valid number. Exiting math mode.\n")


def start_chat():
    print("==========================================")
    print("  Welcome! Your Rule-Based Bot is Activated! :) ")
    print("  (Type 'math' to calculate things!)      ")
    print("==========================================\n")
    
    while True:
        user_message = input("You: ")
        bot_reply = get_bot_response(user_message)
        
        # If the user triggered math mode, intercept and run the calculator function
        if bot_reply == "START_MATH_MODE":
            run_math_calculator()
        else:
            print(f"Bot: {bot_reply}\n")
            
        if "goodbye" in bot_reply.lower():
            print("--- Session Ended ---")
            sys.exit()

if __name__ == "__main__":
    start_chat()
