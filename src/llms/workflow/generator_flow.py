import time
import logging
from typing import List, Optional, TypedDict
from src.config.config import base_config
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langchain.messages import HumanMessage, SystemMessage, AIMessage
from src.llms.workflow.meomry import TTLMemorySaver
from src.llms.providers.open_ai_provider import OpenAIProvider, Moderator
from src.llms.helpers.prompt_helpers import OpenAILLMPrompts


logger = logging.getLogger("Survey Generator API")


class AgentState(TypedDict):
    messages: List[str]
    route: str
    output: Optional[str]


class GeneralSurvey:
    def __init__(self):
        logger.info("lang_flow | Initializing General Survey Agent")
        self.system_prompt = OpenAILLMPrompts.MAIN_PROMPT.value[0]
        self.state = AgentState(messages=[SystemMessage(content=self.system_prompt)])
        self.llm = OpenAIProvider().set_client()
        self.memory = TTLMemorySaver(MemorySaver(), ttl_hours=24)
        self.validator = Moderator()
        logger.info("lang_flow | TTLMemorySaver initialized (24 hours)")

    def update_state_with_user_message(self, user_input: dict):
        logger.info(f"lang_flow | update_state_with_user_message | mode={user_input['function']}")
        # TODO:: check out how user input will be based on our scenarios
        if user_input['function'] == 'generate':
            self.state['messages'].append(HumanMessage(content=f'{user_input['data']['description']}\n,'
                                                          f'focus_areass:{",".join(user_input['data']['focus_area'])}. '
                                                          f'{user_input['data']['num_questions'] if user_input['data']['num_questions'] and user_input['data']['num_questions']< 6 else '3'} items per focus area'))
        elif user_input['function'] == 'regenerate':
            self.state['messages'].append(HumanMessage(content=f'{OpenAILLMPrompts.REGENERATE.value[0]}.{user_input['feedback'] if user_input['feedback'] else ''}'))
        self.state['route'] = user_input['function']
        logger.info(f"lang_flow | update_state: route set to {self.state['route']}")
        return self

    def router_node(self, state: AgentState):
        logger.info(f"lang_flow | [CALL] router_node() | mode={self.state['route']}")
        return self.state

    def generate_node(self, state: AgentState):
        logger.info("lang_flow | [CALL] generate_node()")

        r = self.llm.invoke(self.state["messages"])
        self.state["messages"].append(r['raw'])

        logger.info(
            f"lang_flow | [CALL] generate_node() | "
            f"finish_reason:{r['raw'].response_metadata['finish_reason']}, "
            f"token_usage: completion_token:{r['raw'].response_metadata['token_usage']['completion_tokens']}, "
            f"prompt_tokens:{r['raw'].response_metadata['token_usage']['prompt_tokens']}, "
            f"total_token:{r['raw'].response_metadata['token_usage']['total_tokens']}"
        )

        return {"output": r['parsed']}

    def regenerate(self, state: AgentState):
        logger.info("lang_flow | [CALL] regenerate_node()")
        r = self.llm.invoke(self.state["messages"])
        self.state["messages"].append(r['raw'])
        logger.info(f"lang_flow | [CALL] regenerate | "
                    f"finish_reason:{r['raw'].response_metadata['finish_reason']}, "
                    f"token_usage: completion_token:{r['raw'].response_metadata['token_usage']['completion_tokens']}, "
                    f"prompt_tokens:{r['raw'].response_metadata['token_usage']['prompt_tokens']}, "
                    f"total_token:{r['raw'].response_metadata['token_usage']['total_tokens']}")
        return {"output": r['parsed']}

    def warning_nodes(self, state:AgentState):
        logger.info("lang_flow | [CALL] warning_node()")
        violation_message = f'{base_config["OpenAIModeration"]["violation_message"]}. {self.state["messages"][-1].content}' if isinstance(self.state["messages"][-1], AIMessage) else base_config["OpenAIModeration"]["violation_message"]
        return{"output": {'violation':violation_message,
                          'title': None,
                          'description': None,
                          'data': None
                          }}
    def check_user_input(self, state:AgentState):
        logger.info("lang_flow | [CALL] check_user_input()")
        r = self.validator.moderate(state['messages'][-1].content)
        if r["flagged"]:
            logger.info(msg=f"lang_flow | User Input is **Flagged** |{r["moderation_result"]["violation_categories"].lstrip(":")}")
            self.state["messages"].append(AIMessage(content=r["moderation_result"]["violation_categories"].lstrip(":")))
            self.state["route"]="warning"
            return self.state
        else:
            logger.info(msg=f"lang_flow | User Input is Not Flagged")
            return self.state
    def graph_build(self):
        logger.info("lang_flow | [CALL] graph_build | Building LangGraph")
        workflow = StateGraph(AgentState)
        workflow.add_node("validator", self.check_user_input)
        workflow.add_node("router", self.router_node)
        workflow.add_node("warning", self.warning_nodes)
        workflow.add_node("generate", self.generate_node)
        workflow.add_node("regenerate", self.regenerate)


        workflow.set_entry_point("validator")

        workflow.add_conditional_edges(
            "router",
            lambda state: state["route"],
            {
                "generate": "generate",
                "regenerate": "regenerate",
                "warning":"warning",
            }
        )
        workflow.add_edge("validator", "router")
        workflow.add_edge("generate", END)
        workflow.add_edge("regenerate", END)
        workflow.add_edge("warning", END)

        self.app = workflow.compile(checkpointer=self.memory)
        logger.info("lang_flow | Graph successfully compiled")

        return self

    def invoke(self, user_input, config=dict()):
        logger.info(f"lang_flow | [CALL] invoke() | mode={user_input['function']}")
        if not self.app:
            logger.error("lang_flow. | ERROR: graph not built before invoke()")
            raise ValueError("Graph not setup. Call graph_build() first!")

        self.update_state_with_user_message(user_input)
        logger.info("lang_flow| State updated with user message")
        return self.app.invoke(self.state, config=config)

    def get_current_state(self):
        logger.info("lang_flow | [CALL] get_current_state")
        return self.state