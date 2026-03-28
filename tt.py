import requests
import logging
import random

# ====================== 日志配置（保持不变） ======================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ====================== 全局配置（完全原样） ======================
base_url = "https://api2.ai-eqa.com"
headers = {
    "Content-Type": "application/json",
    "authorization": ""
}

# 全量字典数据
all_grade_data = {}
all_area_data = {}

# ====================== 登录模块 ======================
def login_success(phone_t, password_t):
    try:
        url = f"{base_url}/user/login/captcha"
        request_body = {"phone": phone_t, "code": password_t, "scene": 0}
        r = requests.post(url, json=request_body, headers=headers)
        content = r.json()

        assert r.status_code == 200, f'预期状态码200，实际：{r.status_code}'
        assert content.get("code") == 200, f"预期业务码200，实际：{content.get('code')}"
        assert "msg" in content

        logger.info(f"登录成功：{phone_t}")
        if "token" in content.get("data", {}):
            headers["authorization"] = content["data"]["token"]
            logger.info("Token 已更新到请求头")
    except Exception as e:
        logger.error(f"登录失败：{e}")
        raise

def login_false(error_text, phone_t, password_t):
    try:
        url = f"{base_url}/user/login/captcha"
        request_body = {"phone": phone_t, "code": password_t, "scene": 0}
        r = requests.post(url, json=request_body, headers=headers)
        content = r.json()

        assert r.status_code == 200
        assert content.get("code") == 400
        logger.info(f"登录失败用例【{error_text}】执行通过")
    except Exception as e:
        logger.error(f"登录失败用例【{error_text}】执行失败")
        raise

# ====================== 孩子列表 & 详情 ======================
def get_childrens():
    try:
        url = f"{base_url}/children/list"
        r_get = requests.get(url, headers=headers)
        children_context = r_get.json()

        assert r_get.status_code == 200
        assert children_context.get("code") == 200

        data_list = children_context.get("data", [])
        child_len = len(data_list)
        first_id = data_list[0].get("id") if child_len > 0 else None
        logger.info(f"孩子数量：{child_len}，首个ID：{first_id}")
        return child_len, first_id
    except Exception as e:
        logger.error(f"获取孩子列表失败：{e}")
        raise

def get_fir_children(children_id):
    try:
        url = f"{base_url}/children/checkChildrenInfo/{children_id}"
        params = {"id": children_id}
        res = requests.get(url, params=params, headers=headers)
        return res.json().get("data", {})
    except Exception as e:
        logger.error(f"获取孩子详情失败：{e}")
        raise

# ====================== 孩子新增 / 修改 / 删除 ======================
def add_children(len_child, children_info):
    try:
        if len_child >= 3:
            logger.info("孩子数量已达上限，无法新增")
            return

        url = f"{base_url}/children/add"
        add_post = requests.post(url, json=children_info, headers=headers)
        assert add_post.status_code == 200
        assert add_post.json().get("code") == 200
        logger.info("新增孩子成功")
    except Exception as e:
        logger.error(f"新增孩子失败：{e}")
        raise

def put_children(first_info, key, value):
    try:
        url = f"{base_url}/children/updateChildrenInfo"
        update_info = first_info.copy()
        update_info[key] = value

        r_put = requests.put(url, json=update_info, headers=headers)
        assert r_put.status_code == 200
        assert r_put.json().get("code") == 200
        logger.info(f"修改孩子信息【{key}】成功")
        return r_put.json()
    except Exception as e:
        logger.error(f"修改孩子失败：{e}")
        raise

def del_children(len_child, child_ID):
    try:
        if len_child <= 0:
            logger.info("无孩子可删除")
            return

        url = f"{base_url}/children/deleteChildren/{child_ID}"
        params = {"id": child_ID}
        del_c = requests.delete(url, params=params, headers=headers)
        assert del_c.status_code == 200
        assert del_c.json().get("code") == 200
        logger.info(f"删除孩子【{child_ID}】成功")
    except Exception as e:
        logger.error(f"删除孩子失败：{e}")
        raise

# ====================== 字典数据加载 ======================
def get_all_info():
    try:
        # 年级学段
        grade_res = requests.get(f"{base_url}/grade/list", headers=headers)
        all_grade_data.update(grade_res.json())

        # 省市区
        area_res = requests.get(f"{base_url}/region/list", headers=headers)
        all_area_data.update(area_res.json())

        logger.info("全量字典数据加载完成")
    except Exception as e:
        logger.error(f"加载字典失败：{e}")
        raise

# ====================== 【已修复BUG】遍历匹配年级 ======================
def for_grade(stageName, gradeName, semesterName):
    stageId = gradeId = semesterId = None
    logger.info(f"正在匹配：{stageName}-{gradeName}-{semesterName}")

    for stage in all_grade_data.get("data", []):
        if stage["name"] == stageName:
            stageId = stage["id"]
            for grade in stage.get("children", []):
                if grade["name"] == gradeName:
                    gradeId = grade["id"]
                    for semester in grade.get("children", []):
                        if semester["name"] == semesterName:
                            semesterId = semester["id"]
                            break
                    break
            break

    # 【唯一修复：解决 0 值判断失败】
    if stageId is not None and gradeId is not None and semesterId is not None:
        logger.info(f"匹配成功：{stageId} | {gradeId} | {semesterId}")
        return stageId, gradeId, semesterId

    logger.error(f"匹配失败：{stageName}-{gradeName}-{semesterName}")
    raise Exception("学段年级学期匹配失败")

# ====================== 【已修复BUG】遍历匹配地区 ======================
def for_arear(provinceName, cityName, areaName):
    provinceId = cityId = countyId = None

    for province in all_area_data.get("data", []):
        if provinceName == province["name"]:
            provinceId = province["id"]
            for city in province.get("children", []):
                if cityName == city["name"]:
                    cityId = city["id"]
                    for county in city.get("children", []):
                        if areaName == county["name"]:
                            countyId = county["id"]
                            break
                    break
            break

    # 【唯一修复：解决 0 值判断失败】
    if provinceId is not None and cityId is not None and countyId is not None:
        logger.info(f"地区匹配成功：{provinceId} | {cityId} | {countyId}")
        return provinceId, cityId, countyId

    logger.error(f"地区匹配失败：{provinceName}-{cityName}-{areaName}")
    raise Exception("省市区匹配失败")

# ====================== 主执行流程（完全原样） ======================
if __name__ == "__main__":
    try:
        logger.info("===== 开始执行测试流程 =====")

        # 1. 登录
        login_success("28888881688", "881688")

        # 2. 加载全量字典
        get_all_info()

        # 3. 获取孩子列表
        len_child1, child_id1 = get_childrens()

        # 4. 新增孩子
        if len_child1 < 3:
            new_child_info = {
                "childName": "接口自动化新增",
                "idNumber": "",
                "schoolId": 5000,
                "schoolName": "秦皇岛市海港区北港镇鹿头山小学",
                "provinceId": 37, "cityId": 82, "countyId": 83,
                "stageId": 2, "gradeId": 11, "semesterId": 0, "semesterName": "上学期"
            }
            add_children(len_child1, new_child_info)

        # 5. 获取最新孩子并修改
        len_child2, child_id2 = get_childrens()
        if child_id2:
            child_info = get_fir_children(child_id2)

            # 匹配ID
            grade_ids = for_grade(child_info["stageName"], child_info["gradeName"], child_info["semesterName"])
            area_ids = for_arear(child_info["provinceName"], child_info["cityName"], child_info["areaName"])

            # 组装参数
            child_info["stageId"] = grade_ids[0]
            child_info["gradeId"] = grade_ids[1]
            child_info["semesterId"] = grade_ids[2]
            child_info["provinceId"] = area_ids[0]
            child_info["cityId"] = area_ids[1]
            child_info["countyId"] = area_ids[2]
            child_info["childrenId"] = child_id2

            # 执行修改
            new_name = f"put修改_{random.randint(1, 100)}"
            put_children(child_info, "childName", new_name)

        # 6. 删除孩子
        len_child3, child_id3 = get_childrens()
        del_children(len_child3, child_id3)

        logger.info("===== 全部执行成功！=====\n")

        # 执行失败用例
        login_false("手机号密码为空", "", "")
        login_false("密码为空", "28888881374", "")
        login_false("密码错误", "28888881374", "166666")

    except Exception as e:
        logger.error(f"执行失败：{e}")
