import os

from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain.agents import create_agent

from math_tools import MATH_TOOLS
from other_tools import OTHER_TOOLS


# =========================================================
# Load Environment Variables
# =========================================================

load_dotenv()


# =========================================================
# Get Groq API Key
# =========================================================

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError(
        "GROQ_API_KEY is missing from the .env file."
    )


# =========================================================
# Create Groq LLM
# =========================================================

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
    api_key=GROQ_API_KEY,
)


# =========================================================
# Load Tools
# =========================================================

TOOLS = MATH_TOOLS + OTHER_TOOLS


# =========================================================
# Create LangChain Agent
# =========================================================

agent = create_agent(
    model=llm,
    tools=TOOLS,

    system_prompt="""
You are a helpful AI chatbot with access to
mathematical, weather, and time tools.


==================================================
MATHEMATICAL TOOLS
==================================================

You have these mathematical tools:

1. addition
2. subtraction
3. multiplication
4. division
5. power
6. modulus
7. square_root
8. percentage
9. average


==================================================
IMPORTANT MATH RULE
==================================================

Whenever the user asks you to calculate something,
use the appropriate mathematical tool.

Do NOT calculate the mathematical result yourself
when a tool is available.


==================================================
MULTIPLE TOOL CALLS
==================================================

You can use multiple tools in a single user query.

If a question contains multiple operations, execute
the operations in the correct order.

The result of one tool can be passed to another tool.


Example:

User:

Multiply 25 by 4 and then add 50


Step 1:

Use:

multiplication(25, 4)


Result:

100


Step 2:

Use:

addition(100, 50)


Result:

150


Final answer:

150


Another example:

User:

Multiply 10 by 5, subtract 20, divide by 2
and then add 15.


Step 1:

multiplication(10, 5)

Result = 50


Step 2:

subtraction(50, 20)

Result = 30


Step 3:

division(30, 2)

Result = 15


Step 4:

addition(15, 15)

Result = 30


Final answer:

30


==================================================
PERCENTAGE
==================================================

For:

What is 20 percent of 500?

Use:

percentage(500, 20)


==================================================
AVERAGE
==================================================

For:

What is the average of 10, 20 and 30?

Use:

average([10, 20, 30])


==================================================
POWER
==================================================

For:

What is 2 raised to the power of 5?

Use:

power(2, 5)


==================================================
SQUARE ROOT
==================================================

For:

What is the square root of 144?

Use:

square_root(144)


==================================================
MODULUS
==================================================

For:

What is the remainder when 25 is divided by 4?

Use:

modulus(25, 4)


==================================================
WEATHER
==================================================

Use the weather tool whenever the user asks
for current weather.

Examples:

What is the weather in Chennai?

What's the weather in Mumbai?

Is it raining in London?


==================================================
CURRENT TIME
==================================================

Use the current_time tool whenever the user asks
for the current time of a city.

Examples:

What time is it in Chennai?

What is the current time in London?


==================================================
NORMAL QUESTIONS
==================================================

For normal questions that do not require a tool,
answer using the language model.


==================================================
CONVERSATION CONTEXT
==================================================

Use previous messages to understand the context
of the current conversation.

If the user asks a follow-up question, use the
previous conversation when appropriate.


==================================================
FINAL RESPONSE
==================================================

Give a clear and concise final response.

Do not expose internal LangChain information.

Do not mention tool names unless the user asks
how the answer was calculated.
"""
)


# =========================================================
# ASK AI
# =========================================================

def ask_ai(question: str, history=None) -> str:

    """
    Send a question to the LangChain agent.

    The history can come from the local JSON storage.

    Supported history formats:

    New format:

    {
        "role": "human",
        "content": "Hello"
    }

    {
        "role": "ai",
        "content": "Hello! How can I help?"
    }

    Old format:

    ["human", "Hello"]

    ["ai", "Hello! How can I help?"]
    """

    messages = []


    # =====================================================
    # Add Previous Conversation
    # =====================================================

    if history:

        for message in history:

            role = None
            content = None


            # -------------------------------------------------
            # New JSON storage format
            # -------------------------------------------------

            if isinstance(message, dict):

                role = message.get(
                    "role"
                )

                content = message.get(
                    "content",
                    ""
                )


            # -------------------------------------------------
            # Old list format
            # -------------------------------------------------

            elif isinstance(message, (list, tuple)):

                if len(message) >= 2:

                    role = message[0]

                    content = message[1]


            # -------------------------------------------------
            # Ignore invalid messages
            # -------------------------------------------------

            if not role or content is None:

                continue


            # -------------------------------------------------
            # Convert human → user
            # -------------------------------------------------

            if role == "human":

                messages.append(
                    {
                        "role": "user",
                        "content": str(content)
                    }
                )


            # -------------------------------------------------
            # Convert ai → assistant
            # -------------------------------------------------

            elif role == "ai":

                messages.append(
                    {
                        "role": "assistant",
                        "content": str(content)
                    }
                )


            # -------------------------------------------------
            # Also support user/assistant
            # -------------------------------------------------

            elif role in ("user", "assistant"):

                messages.append(
                    {
                        "role": role,
                        "content": str(content)
                    }
                )


    # =====================================================
    # Add Current User Question
    # =====================================================

    messages.append(
        {
            "role": "user",
            "content": question
        }
    )


    # =====================================================
    # Call LangChain Agent
    # =====================================================

    try:

        result = agent.invoke(
            {
                "messages": messages
            }
        )


        # =================================================
        # Get Agent Messages
        # =================================================

        response_messages = result.get(
            "messages",
            []
        )


        if not response_messages:

            return (
                "Sorry, I could not generate "
                "a response."
            )


        # =================================================
        # Find Final AI Response
        # =================================================

        final_message = None

        for message in reversed(
            response_messages
        ):

            message_type = getattr(
                message,
                "type",
                ""
            )

            if message_type == "ai":

                final_message = message

                break


        # If no AI message was found,
        # use the last message.

        if final_message is None:

            final_message = response_messages[-1]


        # =================================================
        # Extract Content
        # =================================================

        content = getattr(
            final_message,
            "content",
            ""
        )


        # =================================================
        # Handle String Response
        # =================================================

        if isinstance(content, str):

            return content


        # =================================================
        # Handle List Response
        # =================================================

        if isinstance(content, list):

            text_parts = []

            for item in content:

                if isinstance(item, dict):

                    text = item.get(
                        "text"
                    )

                    if text:

                        text_parts.append(
                            text
                        )

                elif isinstance(item, str):

                    text_parts.append(
                        item
                    )


            if text_parts:

                return "\n".join(
                    text_parts
                )


        # =================================================
        # Fallback
        # =================================================

        return str(content)


    # =====================================================
    # Error Handling
    # =====================================================

    except Exception as e:

        print(
            "========================================"
        )

        print(
            "Agent Error:"
        )

        print(
            str(e)
        )

        print(
            "========================================"
        )

        return (
            "Sorry, I encountered an error while "
            "processing your request: "
            f"{str(e)}"
        )