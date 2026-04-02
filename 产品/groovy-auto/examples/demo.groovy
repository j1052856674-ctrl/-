int NO_VALUE_int = 0
String NO_VALUE_string = ""
double NO_VALUE_double = -1.0
String FIELD_STATUS = "field_status"
String ERROR_REASON = "error_reason"
JSONObject result = new JSONObject()
JSONObject queryRecord = new JSONObject()

def errors = { Map<String, String> fieldReasons,
               Map<String, Object> fieldValues = [:],
               Map<String, Object> fieldDefaults = [:] ->

    JSONObject ret = new JSONObject()
    JSONObject fieldStatus = new JSONObject()
    JSONObject errorReasons = new JSONObject()

    fieldReasons.each { fieldName, reason ->
        // 获取该字段的默认值
        def defaultValue
        if (fieldDefaults.containsKey(fieldName)) {
            defaultValue = fieldDefaults[fieldName]
        } else if (fieldDefaults.containsKey('*')) {
            defaultValue = fieldDefaults['*']
        } else {
            defaultValue = NO_VALUE_int   // 这里使用原来的常量NO_VALUE_int
        }
        ret.put(fieldName, fieldValues.getOrDefault(fieldName, defaultValue))
        fieldStatus.put(fieldName, 500)
        errorReasons.put(fieldName, reason)
    }

    ret.put(FIELD_STATUS, fieldStatus)
    ret.put(ERROR_REASON, errorReasons)
    return ret
}

def success = { Map<String, String> fieldValues = [:] ->
    JSONObject ret = new JSONObject()
    JSONObject fieldStatus = new JSONObject()

    // 将字段值直接放在最外层，同时记录状态码
    fieldValues.each { fieldName, value ->
        ret.put(fieldName, value != null ? value : NO_VALUE_int)  // 字段值置于顶层
        fieldStatus.put(fieldName, 200)         // 状态码单独记录
    }
    // 添加状态码字段
    ret.put(FIELD_STATUS, fieldStatus)
    return ret
}
def sc_if_vaild_gift_card = NO_VALUE_int
def sc_gift_card_vaild_time = NO_VALUE_string

def sdf = new java.text.SimpleDateFormat("yyyy-MM-dd HH:mm:ss")

try {
    JSONObject request = new JSONObject()
    request.put ( "uid", inputParam.getInteger("uid") )
    //queryRecord.put ( "request", request )
    JSONObject reponse = @HjbActivityPlanService_queryActiveEquityByUid(request)
    queryRecord.put ( "reponse", reponse)
    if(reponse){
    def equityEndTime = reponse.equityEndTime
    if(equityEndTime) {
    def date = new Date(equityEndTime as long)
    sc_gift_card_vaild_time = sdf.format(date)
    }
    if (reponse.equityStatus== "ACTIVE") {
        sc_if_vaild_gift_card = 1
        }
    }
} catch (
Exception e
) {
    // 定义错误原因和字段值
    def fieldReasons = [
            "sc_if_vaild_gift_card": e.message,
            "sc_gift_card_vaild_time": e.message,
    ]

    def fieldValues = [
            "sc_if_vaild_gift_card": sc_if_vaild_gift_card,
            "sc_gift_card_vaild_time": sc_gift_card_vaild_time,
    ]

    def fieldDefaults = [
            "sc_if_vaild_gift_card": NO_VALUE_int,
            "sc_gift_card_vaild_time": NO_VALUE_string,

    ]
    return errors(fieldReasons, fieldDefaults,fieldDefaults)
}

result = success(
        "sc_if_vaild_gift_card": sc_if_vaild_gift_card,
        "sc_gift_card_vaild_time": sc_gift_card_vaild_time,
)
result.put ( "queryRecord", queryRecord )
return result