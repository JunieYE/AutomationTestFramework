## 一、框架介绍

本框架主要是基于 Python + pytest + selenium + pytest-html/Allure + loguru  + 邮件通知/企业微信通知/钉钉通知 实现的WEB UI自动化框架。

## 二、实现功能
- 基于PageObject设计模式结合，该平台可实现测试用例的自动化执行及自动化测试报告的生成同时包括自动化测试执行时，用例失败的截图操作。
- 使用webdriver_manager自动下载webdriver，告别手动下载，再也不用担心webdriver版本问题了。
- 支持通过命令行指定一个运行浏览器，切换浏览器无忧。
- 支持通过命令行指定运行环境，实现环境一键切换，解决多环境相互影响问题
- 采用loguru管理日志，可以输出更为优雅，简洁的日志
- 钉钉、企业微信通知: 支持多种通知场景，执行成功之后，可选择发送钉钉、或者企业微信、邮箱通知（暂未实现）
- 框架支持Allure测试报告，可以动态配置所需报告。
- 支持利用allure设置用例优先级，运行指定优先级的用例。


## 三、目录结构
```
├────api_clients/  基础接口保存目录
├────case_data/  保存测试数据
├────config/   相关配置文件
├────lib/   第三方模块保存的目录
├────outputs/   测试报告及测试截图，日志保存的目录
├────tests/    测试用例保存的目录
├────ui_pages/    封装页面元素定位和操作
├────utils/ 公共的工具类
├────pytest.ini
├────README.md
├────requirements.txt
├────run.bat
├────run.py   主运行文件入口
├────shell_scripts.md
 ```

## 四、如何创建用例
### 1. 修改配置文件  `config.config.ini`
1）配置测试环境/生产环境/开发环境相关信息[TEST]、[PRO]、[DEV]等
2）确认[PYTEST]的各项参数，可以调整失败重跑次数`rerun`， 失败重跑间隔时间`reruns_delay`，当达到最大失败数，停止执行`max_fail`
3）指定日志收集级别，由`log_level`控制
4）配置[REPORT]各项参数

### 2. 删除框架中的示例用例数据（多数情况下不需要执行这一步，除非你想自己编写测试用例）
1）删除 `case_data`目录下所有文件
2）删除`ui_pages`目录下所有文件（base_ui.py除外）
3）删除 `test_case`目录下所有编写的用例, `conftest.py`中的内容可以视情况保存或修改

### 3. 编写测试用例
#### 1. 在`ui_pages`目录新建一个`py`文件，用于管理元素的定位以及页面操作方法

#### 2. 在 `case_data`目录下新建一个`yaml`文件，用于管理测试用例中所需的测试数据
- 用例实际执行的数据，需要参考如下：
```yaml
test_cases_dataview:
  view_tracedata:
    allure_story: trace数据浏览
    cases:
      - 机台类型: [YZMTEST]
        机台号: [realtime-duration]
        数据类型: Trace Data
        查询笔数: 1000
        参数: [HEATER_TEMP1, PCW_FLOW1, PUMP_TIME]
        title: trace数据浏览查看chart
        run: true
        severity: critical
```

#### 3. 在 `tests`目录编写测试用例 
- 注意：测试用例命令需要遵循`pytest`命名规则。


## 五、运行自动化测试
### 1.  快速运行
- 双击run.bat（按照默认的运行参数运行）

### 2. 按条件运行
如果想按照特定的参数条件去运行，可以在项目的根目录下打开cmd，输入以下指令：
- 1) 激活虚拟环境：
```shell
.venv\Scripts\activate
```
- 2) 输入以下命令：
```shell
  > python run.py  (默认在test环境运行测试用例, 报告采用allure)
  > python run.py -m demo 在test环境仅运行打了标记demo用例， 默认报告采用allure
  > python run.py -env live 在live环境运行测试用例
  > python run.py -env=test 在test环境运行测试用例
  > python run.py -driver chrome  (使用chrome浏览器运行测试用例)
  > python run.py -env test -report no -driver chrome-headless  在test环境，使用谷歌无头浏览器运行用例，并且生成allure html report
```
