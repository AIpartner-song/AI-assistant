from os.path import exists

import streamlit as st#导入要用的模块
import os#导入操作系统模块
from openai import OpenAI#导入OpenAI模块
# import datetime#引入时间模块    这个比较不好记忆
from datetime import datetime  # 引入时间模块    这个比较不好记忆
import json


# 创建一个函数来保存会话信息生成会话标识的函数
def generate_session_name():
    return datetime.now().strftime("%Y-%m-%d_%H_%M_%S")


#保存会话信息的函数
def save_session():
    if st.session_state.current_session:
        # 构建新的会话对象
        session_date = {"nick_name": st.session_state.nick_name,
                        "nature": st.session_state.nature,
                        "current_session": st.session_state.current_session,
                        "messages": st.session_state['messages']}

        # 创建一个文件来保存数据，sessions 如果不存在则创建
        if not os.path.exists("sessions"):
            os.mkdir("sessions")

        # 保存会话信息到文件
        with open(f"sessions/{st.session_state.current_session_id}.json", "w", encoding="utf-8") as f:
            json.dump(session_date, f, ensure_ascii=False, indent=2)


#加载所有会话列表信息的函数       同理load_sesion是加载指定信息
def load_sessions():
    sessions_list = []
    # 加载sessions目录下的文件。
    if os.path.exists("sessions"):
        file_list = os.listdir("sessions")
        for filename in file_list:
            if filename.endswith(".json"):
               sessions_list.append(filename[:-5])
    sessions_list.sort(reverse=True)
    return sessions_list

#加载指定的会话数据
def load_session(session_name):
    try:
        with open(f"sessions/{session_name}.json", "r", encoding="utf-8") as f:
            session_data = json.load(f)
            st.session_state.messages = session_data['messages']
            st.session_state.nick_name = session_data['nick_name']
            st.session_state.nature = session_data['nature']
            st.session_state.current_session = session_name
    except Exception :
        st.error("会话数据不存在")

#删除指定的会话数据
def delete_session(session_name):
    try:
       if os.path.exists(f"sessions/{session_name}.json"):
        os.remove(f"sessions/{session_name}.json")
        #如果删除的是当前会话则需要更新列表
        if session_name == st.session_state.current_session:
            st.session_state.messages=[]
            st.session_state.current_session = generate_session_name()
        # st.success("会话数据删除成功")
    except Exception as e:
        st.error("删除会话失败")

# 所有会话变量统一初始化
if "current_session" not in st.session_state:
    st.session_state.current_session = generate_session_name()
if "messages" not in st.session_state:
    st.session_state.messages = []
if "nick_name" not in st.session_state:
    st.session_state.nick_name = "王刚"
if "nature" not in st.session_state:
    st.session_state.nature = "粗犷豪放的汉子，拥有深厚的中国传统文化底蕴。"
if "system_prompt" not in st.session_state:
    st.session_state.system_prompt = ""


print("---------->重新执行此文件，渲染展示页面")


st.set_page_config(
    page_title="AI智能伴侣",
    page_icon="👻",
    layout="wide",#控制网页整个布局
    initial_sidebar_state="expanded",#控制侧边栏的状态
    menu_items={}
)


#大标题
st.title("AI智能伴侣")

#logo
st.logo("入门学习/resource/logo.png")

#系统提示词
system_prompt = """
    你叫%s，现在是用户的真实伴侣，请完全带入角色。:
    规则:
         1.每次只回复一条信息
         2.禁止任何场景或状态描述性文字
         3.匹配用户语言
         4.回复得体，想聊天一样 
         5.有需要的话可以用emoji表情包
         6.用符合伴侣性格的方式对话
         7.回复的内容要充分体现伴侣的性格特征
    伴侣性格：
          %s
    请你严格遵守上述规则来恢复用户的问题。
 """


# 初始化聊天信息   session_state用来保存聊天信息，共性聊天内容

#会话标识
if "current_session_id"not in st.session_state:
    #%Y代表年，%m代表月，%d代表日，%H代表时，%M代表分，%S代表秒
   st.session_state.current_session_id=generate_session_name() # 将当前时间保存到会话状态中，用于标识当前会话，方便后续查询和管理


    #展示聊天信息（遍历聊天信息）
st.text(f"当前会话名称:{st.session_state.current_session}")#展示当前会话名称
for message in st.session_state.messages:#判断聊天信息是否为空，如果不为空，则遍历聊天信息
    st.chat_message(message['role']).write(message['content'])
    #以下代码是比较繁琐的代码，可以简化像上面那个代码。
    # if message['role'] == 'user':#判断聊天信息中的角色是否为用户
    #     st.chat_message("user").write(message['content'])#如果是用户，则展示用户信息
    # elif message['role'] == 'assistant':#判断聊天信息中的角色是否为助手
    #     st.chat_message("assistant").write(message['content'])#如果是助手，则展示助手信息


#创建与AI大模型交互的客户端对象，AI大模型的调用是从deep seek调用测试里面复制粘贴过来或者从官网里面调过来
client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url="https://api.deepseek.com")


#左侧的侧边栏
# st.sidebar.subheader("伴侣信息")#添加一个子标题
# nick_name=st.sidebar.text_input("昵称")#添加一个文本输入框，用于输入昵称,在侧边制作输入框需要使用st.sidebar，然后还需要一个变量来接受输入的东西。
#由于上面的代码在有很多伴侣名称的时候，不方便管理，所以可以使用with st.sidebar来制作输入框。
with st.sidebar:#with是streamlit中的上下文管理器。


    #会话管理
    st.subheader("AI控制面板")

    #新建会话按钮
    if st.button("新建会话",width="stretch",icon="🪄"):
        save_session()  # 保存当前会话信息

        # 新建会话
        st.session_state.messages = []
        st.session_state.current_session = generate_session_name()
        st.session_state.current_session_id = generate_session_name()
        save_session()  # 保存新会话信息

        st.rerun()#重新运行当前页面

    #%Y代表年，%m代表月，%d代表日，%H代表时，%M代表分，%S代表秒

 #会话历史
    st.text("会话历史")
    sessions_list = load_sessions()
    for session in sessions_list:
        col1,col2=st.columns([4,1])#两个按钮放在一排按照3比2的宽度来放置。
        with col1:
            #三元运算符：如果条件为真，则返回加载会话信息，否则返回第二个表达式的值，值1：if条件else，值2
            if st.button(session, width="stretch", icon="🛸", key=f"load_{session}", type="primary" if session == st.session_state.current_session else "secondary"):
                load_session(session)  # 加载指定会话信息
                st.rerun()
        with col2:
            if st.button(" ", width="stretch", icon="❌️", key=f"delete_{session}"):
                delete_session(session)
                st.rerun()

    #分割线
    st.divider()


    st.subheader("伴侣信息")#添加一个子标题为伴侣信息。

    nick_name=st.text_input("昵称",placeholder="请输入昵称",value=st.session_state.nick_name)#添加一个文本输入框，用于输入昵称,然后还需要一个变量来接受输入的东西。
    if nick_name:#如果昵称不为空，则保存昵称
        st.session_state['nick_name'] = nick_name
                                 #placeholder=""表示当输入框为空时，显示的提示文字,value=""表示输入框的默认值,就是我一开始给他设定的人设。
    nature=st.text_area("伴侣性格",placeholder="请输入性格",value=st.session_state.nature)#添加一个文本输入框，用于输入伴侣性格,然后还需要一个变量来接受输入的东西。
    if nature:#如果伴侣性格不为空，则保存伴侣性格
        st.session_state['nature'] = nature


#聊天输入框
prompt = st.chat_input("请输入您的问题：")
if prompt:#字符串会自动转换为布尔值，如果字符串非空，则为Ture,否则则为False
    st.chat_message("user").write(prompt)
    print("--------->调用AI大模型，提示词:", prompt)


    #保存用户输入的提示词
    st.session_state['messages'].append({"role": "user", "content": prompt})


    #调用大模型
    print([{"role": "system", "content": system_prompt}, *st.session_state['messages']])#deep seek调用测试中复制调用过来的代码，
    response = client.chat.completions.create(
        model="deepseek-v4-pro",
        messages=[                                      #加%是因为system_prompt中包含%s，需要传入参数
            {"role": "system", "content": system_prompt % (st.session_state.nick_name, st.session_state.nature)},  # %s是占位符，% (st.session_state.nick_name, st.session_state.nature)是传入的参数
            *st.session_state['messages']#前面加*号表示解包，将列表中的元素展开，让大模型具有会话记忆的功能
        ],
        stream=True,
        reasoning_effort="high",
        extra_body={"thinking": {"type": "enabled"}}
    )


    #  #输出大模型返回值 非流式输出的封装方式
    # print("<-------大模型返回值:", response.choices[0].message.content)
    # st.chat_message("assistant").write(response.choices[0].message.content)
    #流式输出的封装方式(遍历出来）
    response_message=st.empty()#创建一个空对象,用于展示大模型的结果
    full_response=" "#以下段落是从Apifox中将stream=False改为True(即改为流式输出），右边content会变化
    for chunk in response:#遍历大模型返回值
        if chunk.choices[0].delta.content is not None:#做一个判断语句来判断大模型返回值中是否包含内容
            content = chunk.choices[0].delta.content
            full_response += content#累加，一个字一个字的响应出来，然后再累加起来
            response_message.write(full_response)#最终返回结果展示在聊天框中


    #保存大模型返回值
    st.session_state['messages'].append({"role": "assistant", "content": full_response})

    #保存会话信息
    save_session()
