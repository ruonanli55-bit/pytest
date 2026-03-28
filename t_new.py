import requests
import logging
import random

# 配置日志（同时输出到控制台和文件）
# 日志系统的全局配置函数，用于设置根日志器（root logger）的基本配置，basicConfig() 只能在第一次调用时生效，后续调用会被忽略
logging.basicConfig(
    level=logging.INFO,  # 设置日志级别，低于此级别的日志不会输出
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',   # 定义日志的输出格式
    handlers=[    # 指定日志输出的目的地列表
        logging.FileHandler('app.log', encoding='utf-8'),  # 保存到文件
        logging.StreamHandler()  # 输出到控制台
    ]
)
logger = logging.getLogger(__name__)   # 创建或获取一个logger实例


base_url = "https://api2.ai-eqa.com"
# **新建字典方式1,设置请求头信息  "authorization": ""
headers ={
    "Content-Type": "application/json",
    "authorization": ""
    }
# 新增全量字典，学段/年级/学期  省市区
all_grade_data = {}  # 学段年级学期
all_area_data = {}   # 省市区


# 登陆成功函数+获取学段/年级/学期全量数据
def login_success(phone_t, password_t):
    # print("\n" + "=" * 50)
    # print("【练习1】登录成功接口测试")
    # print("=" * 50)
    # 登陆接口
    last_point = "/user/login/captcha"
    url = base_url + last_point
    # **新建字典方式2，设置请求体数据，账号密码从函数传参中获取
    request_body = dict(phone=phone_t, code=password_t, scene=0)
    # 接口进行post请求
    try:
        r = requests.post(f"{url}", json=request_body, headers=headers)
        # 接口返回的content格式是bytes类型的json数据，直接调用 .json() 方法,解码+解析
        logger.info("登陆用户：%s，密码：%s", phone_t, password_t)
        content = r.json()
        # 状态码断言
        assert r.status_code == 200, f'预期状态码200，实际：{r.status_code}'
        # 业务码断言
        assert content.get("code", {}) == 200, f"预期业务码200，实际：{content['code']}"
        # 字段存在断言
        assert "msg" in content
        logger.info(f"登陆成功，响应文本{content}")
        # 提取token
        if "token" in content.get("data", {}):
            # **字典赋值，将token提取到请求头信息里
            headers["authorization"] = content["data"]["token"]
            logger.info(f"提取token成功，headers：{headers}")
        else:
            logger.error("获取token失败")
    # 断言失败
    except AssertionError as ae:
        logger.error("登陆成功函数，断言失败")
        return False
    except requests.exceptions.Timeout:
        logger.error("登陆成功函数，请求超时")
    except requests.exceptions.HTTPError:
        logger.error("登陆成功函数，http错误")
    except Exception as e:
        logger.error(f"登陆成功函数，报错信息：{e}")


# 登陆失败函数
def login_false(error_text, phone_t, password_t):
    logger.info("登陆用户：%s，密码：%s，错误原因：%s", phone_t, password_t, error_text)
    # print("\n" + "=" * 50)
    # print("【练习】登录失败接口测试", error_text)
    # print("=" * 50)
    # 登陆接口
    last_point = "/user/login/captcha"
    url = base_url + last_point
    # **新建字典方式2，设置请求体数据，账号密码从函数传参中获取
    request_body = dict(phone=phone_t, code=password_t, scene=0)
    try:
        # 接口进行post请求
        r = requests.post(f"{url}", json=request_body, headers=headers)
        # 接口返回的content格式是bytes类型的json数据，直接调用 .json() 方法,解码+解析
        content = r.json()
        # 状态码断言
        assert r.status_code == 200, f'预期状态码200，实际：{r.status_code}'
        # 业务码断言
        assert content.get("code", {}) == 400, f"预期业务码400，实际：{content['code']}"
        logger.info(f"登陆失败，响应文本{content}")
    # 断言失败
    except AssertionError as ae:
        logger.error("登陆失败函数，断言失败")
        return False
    except requests.exceptions.Timeout:
        logger.error("登陆失败函数，请求超时")
    except requests.exceptions.HTTPError:
        logger.error("登陆失败函数，http错误")
    except Exception as e:
        logger.error(f"报错信息：{e}")


# get请求--获取孩子列表
def get_childrens():
    # print("\n" + "=" * 50)
    # print("【练习2】获取孩子列表接口测试")
    # print("=" * 50)
    last_point = "/children/list"
    url = base_url + last_point
    # get请求，注意请求头要加上headers=
    r_get = requests.get(url, headers=headers)
    children_context = r_get.json()
    logger.info(f"获取孩子列表：{children_context}")
    assert r_get.status_code == 200
    assert children_context.get("code", {}) == 200
    assert "success" in children_context.get("msg", {})
    child_len = len(children_context.get("data", {}))
    first_id = None
    # 判断是否有孩子，有孩子返回孩子列表，没有孩子返回空列表
    if child_len > 0:
        # 获取第一个孩子的信息
        first_id = children_context.get("data", {})[0].get("id", [])
        logger.info(f"有{child_len}个孩子，第一个孩子的ID是{first_id}")
        return child_len, first_id
    else:
        # print("没有孩子")
        logger.info(f"没孩子")
        return child_len, first_id


# 新增孩子(传参：当前孩子数量，新增孩子信息)
def add_children(len, children_info):
    last_point = "/children/add"
    url = base_url + last_point
    try:
        # 判断孩子数量是否<3，否则无法新增
        if len < 3:
            # 传参孩子信息，调用接口
            add_post = requests.post(url, json=children_info, headers=headers)
            context_add = add_post.json()
            # 断言
            assert add_post.status_code == 200
            assert context_add.get("code") == 200
            logger.info(f"新增孩子成功，新增孩子信息：{context_add.get('data')}")
        else:
            logger.info("新增孩子失败，最多创建3个孩子")
    except AssertionError as AE:
        logger.error("新增孩子断言失败")
    except Exception as e:
        logger.error(f"新增孩子报错，报错信息：{e}")


# 获取全量信息
def get_all_info():
    last_point1 = "/grade/list"
    url1 = base_url + last_point1
    last_point2 = "/region/list"
    url2 = base_url + last_point2
    try:
        # 获取全量年级学期接口
        get_grade = requests.get(url1, headers=headers)
        all_grade = get_grade.json()
        all_grade_data.update(all_grade)
        # logger.info(f"获取全量学段/年级/学期：{all_grade_data}")
        # 获取全量省市区接口
        get_area = requests.get(url2, headers=headers)
        all_area = get_area.json()
        all_area_data.update(all_area)
        # logger.info(f"获取全量省市区：{all_area_data}")
        logger.info("全量省市区+学段/年级/学期，获取成功")
    except Exception as e:
        logger.error(f"获取基础信息年级、地区失败，{e}")
    # return all_grade_data, all_area_data


# get请求--获取第一个孩子信息 /children/checkChildrenInfo/323?id=323
def get_fir_children(children_id):
    # print("\n" + "=" * 50)
    # print("【练习3】获取第一个孩子信息 接口测试")
    # print("=" * 50)
    last_point = f"/children/checkChildrenInfo/{children_id}"
    url = base_url + last_point
    params = {"id": children_id}
    try:
        get_children = requests.get(url, params=params, headers=headers)
        get_children_info = get_children.json().get("data", {})
        logger.info(f"获取第一个孩子信息{get_children_info}")
        return get_children_info
    except Exception as e:
        logger.error(f"获取第一个孩子信息报错：{e}")


# 遍历循环--学段/年级/学期信息
def for_grade(stageName, gradeName, semesterName):
    # print("\n" + "=" * 50)
    # print("【练习4】遍历接口测试1")
    # print("=" * 50)
    # 初始化ID，防止未赋值
    stageId = None
    gradeId = None
    semesterId = None
    logger.info(f"要查询的孩子信息：{stageName}-{gradeName}-{semesterName}")

    # 1. 找学段
    for stage in all_grade_data.get("data", []):
        if stage["name"] == stageName:
            stageId = stage["id"]
            logger.info(f"stageId匹配到：{stageId}")
            break  # 找到就退出学段循环

    # 2. 找年级
    if stageId is not None:
        for stage in all_grade_data.get("data", []):
            if stage["name"] == stageName:
                for grade in stage.get("children", []):
                    if grade["name"] == gradeName:
                        gradeId = grade["id"]
                        logger.info(f"gradeId匹配到：{gradeId}")
                        break  # 找到就退出年级循环

    # 3. 找学期
    if gradeId is not None:
        for stage in all_grade_data.get("data", []):
            if stage["name"] == stageName:
                for grade in stage.get("children", []):
                    if grade["name"] == gradeName:
                        for semester in grade.get("children", []):
                            if semester["name"] == semesterName:
                                semesterId = semester["id"]
                                logger.info(f"semesterId匹配到：{semesterId}")
                                break  # 找到就退出学期循环
    # 最后统一判断是否全部匹配成功
    if stageId is not None and gradeId is not None and semesterId is not None:
        logger.info("✅ 学段年级学期匹配完全成功！")
        return stageId, gradeId, semesterId
    else:
        logger.error(f"❌ 匹配失败：{stageName}-{gradeName}-{semesterName}")
        raise Exception("学段年级学期匹配失败")


# 遍历循环--省市区信息
def for_arear(provinceName, cityName, areaName):
    provinceId = None
    cityId = None
    countyId = None
    # 遍历学段
    for a_info in all_area_data.get("data", []):
        if provinceName == a_info["name"]:
            # 将省ID赋值
            provinceId = a_info["id"]
            # 将市数据取出来
            a_a = a_info.get("children", [])
            # 遍历市
            for a_area in a_a:
                if cityName == a_area["name"]:
                    # 将市ID赋值
                    cityId = a_area["id"]
                    # 将区数据取出来
                    a_s = a_area.get("children", [])
                    # 遍历区
                    for a_cou in a_s:
                        if areaName == a_cou["name"]:
                            # 将区ID赋值
                            countyId = a_cou["id"]
                            # 找到就跳出区循环
                            break
                    # 找到区就跳出市循环
                    if countyId is not None:
                        break
            # 找到市就跳出省循环
            if cityId is not None:
                break
    # 最后统一判断是否全部匹配成功
    if provinceId and cityId and countyId:
        logger.info(f"✅ 数据提取成功：provinceId={provinceId}，cityId={cityId}，countyId={countyId}")
        return provinceId, cityId, countyId
    else:
        logger.error(f"❌ 匹配失败：{provinceName}-{cityName}-{areaName}")
        raise Exception("省市区匹配失败")


# 写一个put请求--更新孩子信息
def put_children(first_info, key, value):
    # print("\n" + "=" * 50)
    # print("【练习3】修改孩子信息接口测试")
    # print("=" * 50)
    logger.info("修改孩子信息")
    last_point = "/children/updateChildrenInfo"
    url = base_url + last_point
    # 字典更新孩子信息
    update_info = {}
    update_info.update(first_info)
    update_info[key] = value
    try:
        r_put = requests.put(url, json=update_info, headers=headers)
        content = r_put.json()
        logger.info(f"更新孩子信息，预期信息列表：{update_info}")
        # 断言
        assert r_put.status_code == 200
        assert content.get("code", {}) == 200
        # 获取更新后的孩子信息
        new_children = content.get("data", {})
        if new_children:
            logger.info(f"修改成功，孩子信息：{new_children}")
            return new_children
        else:
            logger.info(f"修改孩子信息失败")
    # 断言失败
    except AssertionError as ae:
        logger.error("修改孩子信息，断言失败")
        return False
    except requests.exceptions.Timeout:
        logger.error("修改孩子信息，请求超时")
    except requests.exceptions.HTTPError:
        logger.error("修改孩子信息，http错误")
    except Exception as e:
        logger.error(f"修改孩子信息，报错信息：{e}")


# 写一个delete请求--删除孩子
def del_children(len_child, child_ID):
    last_point = f"/children/deleteChildren/{child_ID}"
    url = base_url + last_point
    params = {"id": child_ID}
    try:
        # 判断孩子数量是否>0否则无法删除
        if len_child > 0:
            del_c = requests.delete(url, params=params, headers=headers)
            context_del = del_c.json()
            assert del_c.status_code == 200
            assert context_del.get("code") == 200
            logger.info(f"删除孩子成功，被删除的孩子ID：{child_ID}")
        else:
            logger.info("删除孩子失败，没有孩子")
    except AssertionError as AE:
        logger.error("删除孩子断言失败")
    except Exception as e:
        logger.error(f"删除孩子报错，报错信息：{e}")


if __name__ == "__main__":
    try:
        # 情况1 登陆成功+新增孩子+修改孩子+删除孩子信息：
        login_success("28888881680", "881680")   # 登陆
        get_all_info = get_all_info()  # 获取全量字典
        child1 = get_childrens()      # 获取孩子列表
        len_child1 = child1[0]
        if len_child1 < 3:   # 判断是否超出新增孩子的最大值
            new_child_info = {"childName": "接口自动化新增", "idNumber": "", "schoolId": 5000,
                              "schoolName": "秦皇岛市海港区北港镇鹿头山小学",
                              "provinceId": 37, "cityId": 82, "countyId": 83, "stageId": 2, "gradeId": 11,
                              "semesterId": 0, "semesterName": "上学期"}
            add_children(len_child1, new_child_info)   # 新增孩子
            child2 = get_childrens()  # 获取孩子列表
            len_child2 = child2[0]
            if len_child2 > 0:
                child_id = child2[1]            # 返回第一个孩子ID
                first_children_info = get_fir_children(child_id)     # 获取第一个孩子信息
                # 提取遍历需要的数据
                stageName = first_children_info.get("stageName")
                gradeName = first_children_info.get("gradeName")
                semesterName = first_children_info.get("semesterName")
                provinceName = first_children_info.get("provinceName")
                cityName = first_children_info.get("cityName")
                areaName = first_children_info.get("areaName")
                # 遍历获取ID数据
                grade_need = for_grade(stageName, gradeName, semesterName)
                area_need = for_arear(provinceName, cityName, areaName)
                # 匹配所需要的数据  提取出来需要用的字段  匹配的内容  匹配到的内容赋值给请求体
                first_children_info["stageId"] = grade_need[0]      # 学段
                first_children_info["gradeId"] = grade_need[1]     # 年级
                first_children_info["semesterId"] = grade_need[2]     # 学期
                first_children_info["provinceId"] = area_need[0]      # 省
                first_children_info["cityId"] = area_need[1]      # 市
                first_children_info["countyId"] = area_need[2]      # 区
                first_children_info["childrenId"] = child_id    # 孩子ID
                logger.info(f"修改前孩子信息：{first_children_info}")
                # 设置修改值
                a = random.randint(1, 100)
                info = {"childName": ["childName", "put调用修改"+str(a)], "idNumber": ["idNumber", str(a)]}
                new_child = put_children(first_children_info, key=info["childName"][0], value=info["childName"][1])
        child3 = get_childrens()  # 获取孩子列表
        len_child3 = child3[0]
        child_id = child3[1]
        del_children(len_child3, child_id)

        # # 情况2：登陆失败
        # login_false(error_text="手机号和密码为空", phone_t='', password_t='')
        # login_false(error_text="密码为空", phone_t='28888888888', password_t='')
        # login_false(error_text="密码错误", phone_t='28888888888', password_t='123456')

    # 断言失败
    except AssertionError as ae:
        logger.error("断言失败")
    except requests.exceptions.Timeout:
        print("请求超时")
        logger.error("请求超时")
    except requests.exceptions.HTTPError:
        print("http错误")
        logger.error("http错误")
    except Exception as e:
        print(f"报错：{e}")
        logger.error(f"报错信息：{e}")
