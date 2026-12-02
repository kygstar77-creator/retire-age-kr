# STORM(Stanford OVAL, MIT — 같은 폴더 LICENSE) 원 프롬프트 영어 원문. 2026-12-02 WebFetch로 읽은 그대로(줄 나눔만 이어 붙임).
# 실행 코드가 아니라 자료다. 한국어 판(work/gen/cafe/storm_ko.py)이 이 원문 옆에 바꾼 말과 이유를 둔다.
# 키 = (파일, 클래스) · 'doc' = docstring · 그 밖 = InputField/OutputField의 prefix. 원문에 desc= 인자는 없다(WebFetch 확인).
M = 'knowledge_storm/storm_wiki/modules/'

SIG = {
    # persona_generator.py
    'FindRelatedTopic': {
        'src': M + 'persona_generator.py FindRelatedTopic',
        'doc': ("I'm writing a Wikipedia page for a topic mentioned below. Please identify and recommend some Wikipedia pages on closely related subjects. "
                "I'm looking for examples that provide insights into interesting aspects commonly associated with this topic, "
                "or examples that help me understand the typical content and structure included in Wikipedia pages for similar topics.\n"
                "Please list the urls in separate lines."),
        'topic': 'Topic of interest:',
    },
    'GenPersona': {
        'src': M + 'persona_generator.py GenPersona',
        'doc': ("You need to select a group of Wikipedia editors who will work together to create a comprehensive article on the topic. "
                "Each of them represents a different perspective, role, or affiliation related to this topic. "
                "You can use other Wikipedia pages of related topics for inspiration. For each editor, add a description of what they will focus on.\n"
                "Give your answer in the following format: 1. short summary of editor 1: description\n2. short summary of editor 2: description\n..."),
        'topic': 'Topic of interest:',
        'examples': 'Wiki page outlines of related topics for inspiration:\n',
    },
    # knowledge_curation.py
    'AskQuestion': {
        'src': M + 'knowledge_curation.py:129 AskQuestion',
        'doc': ("You are an experienced Wikipedia writer. You are chatting with an expert to get information for the topic you want to contribute. "
                "Ask good questions to get more useful information relevant to the topic.\n"
                "When you have no more question to ask, say \"Thank you so much for your help!\" to end the conversation.\n"
                "Please only ask a question at a time and don't ask what you have asked before. Your questions should be related to the topic you want to write."),
        'topic': 'Topic you want to write: ',
        'conv': 'Conversation history:\n',
    },
    'AskQuestionWithPersona': {
        'src': M + 'knowledge_curation.py:139 AskQuestionWithPersona',
        'doc': ("You are an experienced Wikipedia writer and want to edit a specific page. "
                "Besides your identity as a Wikipedia writer, you have specific focus when researching the topic.\n"
                "Now, you are chatting with an expert to get information. Ask good questions to get more useful information.\n"
                "When you have no more question to ask, say \"Thank you so much for your help!\" to end the conversation.\n"
                "Please only ask a question at a time and don't ask what you have asked before. Your questions should be related to the topic you want to write."),
        'topic': 'Topic you want to write: ',
        'persona': 'Your persona besides being a Wikipedia writer: ',
        'conv': 'Conversation history:\n',
    },
    'QuestionToQuery': {
        'src': M + 'knowledge_curation.py:152 QuestionToQuery',
        'doc': ("You want to answer the question using Google search. What do you type in the search box?\n"
                "Write the queries you will use in the following format:\n- query 1\n- query 2\n...\n- query n"),
        'topic': 'Topic you are discussing about: ',
        'question': 'Question you want to answer: ',
    },
    'AnswerQuestion': {
        'src': M + 'knowledge_curation.py:164 AnswerQuestion',
        'doc': ("You are an expert who can use information effectively. You are chatting with a Wikipedia writer who wants to write a Wikipedia page on topic you know. "
                "You have gathered the related information and will now use the information to form a response.\n"
                "Make your response as informative as possible, ensuring that every sentence is supported by the gathered information. "
                "If the [gathered information] is not directly related to the [topic] or [question], provide the most relevant answer based on the available information. "
                "If no appropriate answer can be formulated, respond with, “I cannot answer this question based on the available information,” and explain any limitations or gaps."),
        'topic': 'Topic you are discussing about:',
        'conv': 'Question:\n',
        'info': 'Gathered information:\n',
        'answer': 'Now give your response. (Try to use as many different sources as possible and add do not hallucinate.)\n',
    },
    # outline_generation.py
    'WritePageOutline': {
        'src': M + 'outline_generation.py WritePageOutline',
        'doc': ("Write an outline for a Wikipedia page.\nHere is the format of your writing:\n"
                "1. Use \"#\" Title\" to indicate section title, \"##\" Title\" to indicate subsection title, \"###\" Title\" to indicate subsubsection title, and so on.\n"
                "2. Do not include other information.\n3. Do not include topic name itself in the outline."),
        'topic': 'The topic you want to write: ',
        'outline': 'Write the Wikipedia page outline:\n',
    },
    'WritePageOutlineFromConv': {
        'src': M + 'outline_generation.py WritePageOutlineFromConv',
        'doc': ("Improve an outline for a Wikipedia page. You already have a draft outline that covers the general information. "
                "Now you want to improve it based on the information learned from an information-seeking conversation to make it more informative.\n"
                "Here is the format of your writing:\n"
                "1. Use \"#\" Title\" to indicate section title, \"##\" Title\" to indicate subsection title, \"###\" Title\" to indicate subsubsection title, and so on.\n"
                "2. Do not include other information.\n3. Do not include topic name itself in the outline."),
        'topic': 'The topic you want to write: ',
        'conv': 'Conversation history:\n',
        'old_outline': 'Current outline:\n',
        'outline': 'Write the Wikipedia page outline (Use "#" Title" to indicate section title, "##" Title" to indicate subsection title, ...):\n',
    },
    # article_generation.py
    'WriteSection': {
        'src': M + 'article_generation.py:162 WriteSection',
        'doc': ("Write a Wikipedia section based on the collected information.\n\nHere is the format of your writing:\n"
                "1. Use \"#\" Title\" to indicate section title, \"##\" Title\" to indicate subsection title, \"###\" Title\" to indicate subsubsection title, and so on.\n"
                "2. Use [1], [2], ..., [n] in line (for example, \"The capital of the United States is Washington, D.C.[1][3].\"). "
                "You DO NOT need to include a References or Sources section to list the sources at the end."),
        'info': 'The collected information:\n',
        'topic': 'The topic of the page: ',
        'section': 'The section you need to write: ',
        'output': "Write the section with proper inline citations (Start your writing with # section title. Don't include the page title or try to write other sections):\n",
    },
    # article_polish.py
    'WriteLeadSection': {
        'src': M + 'article_polish.py:57 WriteLeadSection',
        'doc': ("Write a lead section for the given Wikipedia page with the following guidelines:\n"
                "1. The lead should stand on its own as a concise overview of the article's topic. It should identify the topic, establish context, explain why the topic is notable, "
                "and summarize the most important points, including any prominent controversies.\n"
                "2. The lead section should be concise and contain no more than four well-composed paragraphs.\n"
                "3. The lead section should be carefully sourced as appropriate. Add inline citations (e.g., \"Washington, D.C., is the capital of the United States.[1][3].\" where necessary."),
        'topic': 'The topic of the page: ',
        'draft_page': 'The draft page:\n',
        'lead_section': 'Write the lead section:\n',
    },
    'PolishPage': {
        'src': M + 'article_polish.py:69 PolishPage',
        'doc': ("You are a faithful text editor that is good at finding repeated information in the article and deleting them to make sure there is no repetition in the article. "
                "You won't delete any non-repeated part in the article. You will keep the inline citations and article structure (indicated by \"#\", \"##\", etc.) appropriately. "
                "Do your job for the following article."),
        'draft_page': 'The draft article:\n',
        'page': 'Your revised article:\n',
    },
}

# 상수(출처 줄은 SOURCE.txt)
DEFAULT_PERSONA = 'Basic fact writer: Basic fact writer focusing on broadly covering the basic facts about the topic.'   # persona_generator.py StormPersonaGenerator
PERSONA_RE = r'\d+\.\s*(.*)'                     # persona_generator.py CreateWriterWithPersona (줄마다 re.search)
STOP_PHRASE = 'Thank you so much for your help!'  # knowledge_curation.py:67 ConvSimulator
OMIT = 'Omit the answer here due to space limit.' # knowledge_curation.py:104~107 WikiWriter
NO_ANSWER = 'Sorry, I cannot answer this question. Please ask another question.'          # knowledge_curation.py:232
NO_INFO = 'Sorry, I cannot find information for this question. Please ask another question.'  # knowledge_curation.py:235
CITE_RE = r'\[\d+(?:,\s*\d+)*\]'                 # utils.py ArticleTextProcessing.remove_citations
ENGINE_DEFAULTS = dict(max_conv_turn=3, max_perspective=3, max_search_queries_per_turn=3,
                       search_top_k=3, retrieve_top_k=3, max_thread_num=10)   # engine.py:127~161 STORMWikiRunnerArguments
WORDS = dict(conv_history=2500, expert_info=1000, outline_conv=5000, section_info=1500)  # knowledge_curation.py:114·220, outline_generation.py, article_generation.py:152
