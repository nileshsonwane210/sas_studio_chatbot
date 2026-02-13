#!/bin/bash 

############################################################################
# There is a minimum version of BASH required for the CQM Helper. This tests
# that up front and exits if that condition is not meet.
#
# this file requires bash version 4.3-alpha or higher for the declare -n support
#
############################################################################
function testVersion() {
    local TEST_BASH_VERSION

    TEST_BASH_VERSION=$(bash -version)
    IFS=' ' read -ra TBV <<< "$TEST_BASH_VERSION"
    unset IFS

    local found
    found=0
   
    local i
    for i in "${TBV[@]}"; do
        if [ "$i" == "version" ]; then
            found=1
        elif [ $found -ne 0 ]; then
            local version
            local maj
            local min

            version=$i
            maj=${version:0:1}
            min=${version:2:1}

            #echo Version $version
            #echo Maj $maj
            #echo Min $min

            if [ $maj -lt 4 ]; then
                echo CQMHelper.bash requires a minimum of bash version 4.3
                exit 1
            fi
            # if we get past above test we have major version number of 4 or higher
            # so here we test for major of 4 and any minor version less than 3
            if [ $maj -eq 4 -a $min -lt 3 ]; then
                echo CQMHelper.bash requires a minimum of bash version 4.3
                exit 1
            fi
            # if we get past above test we have either major of 5 and higher
            # or we have major of 4 and minor of 3 or above and it both cases
            # we meet minimum requirement
            #echo PASS

            # once we find the version token, the next field is expected to
            # be the version number. No other elements in the array need to
            # be examined
            return
        fi
    done
}

############################################################################
# run the version test first thing
############################################################################
testVersion
    

############################################################################
############################################################################
function finish() {
    if [[ ${cqm_metaData[initialized]} == 1 ]]; then
        close 1
    fi
}
trap finish EXIT

############################################################################
############################################################################
### Entry point for all CQM functions
############################################################################
############################################################################
function cqm() {

    # evaluate the command line args which will invoke the correct method in this
    # namespace. At this point the CQM prefix has been stripped off
    # using $@ and double quotes to preserve each arg uniquely, ie if arg contains
    # spaces in the value, don't want it split into multiple args on next call

    # Don't output on any command whose value might be captured
    # so skip print on all get* commands
    if [[  "$1" != get* && "$1" != add* && "$1" != setMetr* ]]; then
        echo cqm "$@" 1>&2
    fi
    "$@"

    # was using $* - but that was causing spaces in arg values to split terms
    # and adding double quotes treated entire set as 1 arg
}

############################################################################
#
# The declare -A, declares this variable to be an associative array (hashmap)
#
############################################################################
#---------------------------------------------
# stores optional priority string
# key to the assoc array is testLevelPath
#---------------------------------------------

declare -A cqmPriorityMap=()
#---------------------------------------------
# stores start time as a Timestamp
# key to the assoc array is testLevelPath
#---------------------------------------------
declare -A cqmStartTimestampMap=()

#---------------------------------------------
# stores end time as a Timestamp
# key to the assoc array is testLevelPath
#---------------------------------------------
declare -A cqmEndTimestampMap=()

#---------------------------------------------
# stores start time in seconds since epoch
# key to the assoc array is testLevelPath
#---------------------------------------------
declare -A cqmStartEpochSecMap=()

#---------------------------------------------
# stores end time in seconds since epoch
# key to the assoc array is testLevelPath
#---------------------------------------------
declare -A cqmEndEpochSecMap=()

#---------------------------------------------
# elapsed time betwen start/end epoc seconds
# key to the assoc array is testLevelPath
#---------------------------------------------
declare -A cqmElapsedTimeInSecMap=()

#---------------------------------------------
# maintains the start/end stack
#---------------------------------------------
declare -A cqm_stack=()

#---------------------------------------------
# tracks iteration index value within each 
# start/end per testLevelPath
#---------------------------------------------
declare -A cqm_iterationMap=()

#---------------------------------------------
# Stores custom attribute list
# key to the assoc array is testLevelPath
#---------------------------------------------
declare -A metricCustomAttributeListMap=()

#---------------------------------------------
# Stores map associated with the start block
# key to the assoc array is testLevelPath
#---------------------------------------------
declare -A classMap=()

#---------------------------------------------
# Capture all system ENV Vars in this map
#---------------------------------------------
declare -A envMap=()

#---------------------------------------------
# global string containing JSON output data
# that has not been written
#---------------------------------------------
cqm_MAX_PAYLOAD_SIZE=900000
#cqm_MAX_PAYLOAD_SIZE=100000
#cqm_MAX_PAYLOAD_SIZE=10000     # handy while testing to force frequent splits
#cqm_MAX_PAYLOAD_SIZE=1000     # handy while testing to force frequent splits

cqm_PENDING_ERROR_SIZE=0
cqm_PENDING_WRITE=""
cqm_jsonPayload=""
cqm_publishOutDir=""
cqm_segmentTypeCode=""
cqm_segmentValue=""
cqm_priorityCode=""

#---------------------------------------------
# This variable will store the CQM metaData
# which includes:
#       email
#       trace
#       testName
#       testInstanceName
#---------------------------------------------
declare -A cqm_metaData=()

cqm_metaData[initialized]=0
cqm_metaData[version]="2"
cqm_metaData[hostname]=""
cqm_metaData[userId]=""
cqm_metaData[email]=""
cqm_metaData[userId]=""
cqm_metaData[trace]=0
cqm_metaData[testStartTime]=""
cqm_metaData[testEndTime]=""
cqm_metaData[topic]=""
cqm_metaData[broker]=""
cqm_metaData[department]=""
cqm_metaData[normalize]=""
cqm_metaData[sourceSystem]=""
cqm_metaData[testName]=""
cqm_metaData[runName]=""
cqm_metaData[retentionTime]=""
cqm_metaData[typeCode]=""
cqm_metaData[description]=""
cqm_metaData[resultURL]=""
cqm_metaData[resultCode]=""
cqm_metaData[containerName]=""
cqm_metaData[containerId]=""
cqm_metaData[productPlatformCode]=""
cqm_metaData[productPackageCode]=""
cqm_metaData[productPromotionStage]=""
cqm_metaData[productName]=""
cqm_metaData[productVersionNum]=""
cqm_metaData[productTypeCode]=""
cqm_metaData[tempDir]="/tmp"
cqm_metaData[envVarNameList]=""

# double array list implemented as assoc array
declare -A cqm_projectList=()
declare -A cqm_releaseEventList=()
declare -A cqm_infrastructureList=()
declare -A cqm_envVarList=()
declare -A cqm_customAttributeList=()
declare -A cqm_protocolOptionList=()
declare -A cqm_metricCustomAttributeList=()

declare -i cqm_debug=0
declare -i cqm_verbose=0
declare -i cqm_verify=0
declare -i cqm_streaming=0
declare -i cqm_publishSequenceNumber=0
declare -i cqm_isFirst=1
declare -i cqm_publish=0        # debug flag
declare -i cqm_SEQUENCE=0         # debug aid

declare -i cqm_BASH_HELPER_VERSION_NUM=1        # change this after each (significant) edit

declare GLOBAL_TESTLEVEL_PATH="**GLOBAL**"

############################################################################
############################################################################
function kafkaWrite() {
    local msg=$1

    if (( $cqm_verify != 0 )) ; then
        kafkaWriteCQMWeb "$msg"
    else
        kafkaWriteDirect "$msg"
    fi
}

############################################################################
############################################################################
function kafkaWriteDirect() {
    local msg=$1
   
    local headerStr="Content-Type: application/vnd.kafka.json.v2+json; charset=utf-8"

    local topic=${cqm_metaData[topic]}
    local broker=${cqm_metaData[broker]}
    local tempDir=${cqm_metaData[tempDir]}

    local curlProgram="curl"      # assuming that it is in your path
    local maxConnectTime=30       # seconds
    local maxTransferTime=300     # seconds ( 5 min )

    local pid=$$
    local jsonFile="$tempDir/cqm-$pid.json"
    local outFile="$tempDir/out.$pid"
    local errFile="$tempDir/err.$pid"

    # When writing to the TOPIC directly, you must wrap the message payload with a
    # records array containing a value field which contains your payload as the value
    # of the value field.
    echo { \"records\": [ { \"value\": $msg } ] } > $jsonFile;

    local KAFKA_REST_PROXY=""
    # the prod server does not have -prod as part of the name
    if [[ "$topic" = "cqm.dev" ]]; then
        # '-dev' is reserved for admins and deployment testing
        KAFKA_REST_PROXY='https://reg-confluent-rest-test.unx.sas.com'
    else
        # prod and test are collocated on the prod server.
        KAFKA_REST_PROXY='https://reg-confluent-rest.unx.sas.com'
    fi

    local KAFKA_URL_CALL=$KAFKA_REST_PROXY/topics/$topic

    local curlCmd="$curlProgram "
          curlCmd+="--silent "
          curlCmd+="--max-time $maxTransferTime "
          curlCmd+="--connect-timeout $maxConnectTime "
          curlCmd+="--write-out \"HTTP_CODE=%{http_code}\n\" "
          curlCmd+="--insecure "
          curlCmd+="--request "
          curlCmd+="POST "
          curlCmd+="--header \"$headerStr\" "
          curlCmd+="--data-binary "
          curlCmd+="\@$jsonFile "
          curlCmd+=$KAFKA_URL_CALL
          
    ##curlCmd+="--data \"$payload\" "

    local cmd="$curlCmd < /dev/null 1> $outFile 2> $errFile"

    eval $cmd

    if [[ $cqm_verbose = 1 ]]; then
        echo CMD: $curlCmd
    fi

    if [[ -f "$outFile" ]]; then
        echo -n "Send to CQM "
        cat $outFile | grep '^OK'
        # if status of grep was non-zero - did not find OK dump entire output
        if [[ $? != 0 ]]; then
            cat $outFile 
        fi
    else
        echo "No output from curl"
    fi

    if [[ -f "$errFile" ]]; then
        cat $errFile | sed -e 's/^/ERR: /'
    fi

    rm $jsonFile $outFile $errFile
}

############################################################################
############################################################################
function kafkaWriteCQMWeb() {
    local msg=$1

    local topic=${cqm_metaData[topic]}
    local broker=${cqm_metaData[broker]}
    local tempDir=${cqm_metaData[tempDir]}

    local pid=$$
    local jsonFile="$tempDir/cqm-$pid.json"
    local outFile="$tempDir/out.$pid"
    local errFile="$tempDir/err.$pid"

    echo $msg > $jsonFile;

    local curlProgram="curl"      # assuming that it is in your path
    local maxConnectTime=30       # seconds
    local maxTransferTime=300     # seconds ( 5 min )

    # should get "https://${SysConfig!CurlProgram}"
    local curlCmd="$curlProgram "
          curlCmd+="--silent "
          curlCmd+="--max-time $maxTransferTime "
          curlCmd+="--connect-timeout $maxConnectTime "
          curlCmd+="--write-out \"%{http_code}\" "
          curlCmd+="--insecure "
          curlCmd+="-i "
          curlCmd+="-X "
          curlCmd+="POST "
          curlCmd+="-H "
          curlCmd+="\"Content-Type: application/json\" "
          curlCmd+="--data-binary "
          curlCmd+="\@$jsonFile "
          curlCmd+="http://cqmweb.na.sas.com/SendToBroker?topic=$topic"


    local cmd="$curlCmd < /dev/null 1> $outFile 2> $errFile"

#echo "kafkaWrite JSON"
#echo "$msg"
#echo "kafkaWrite END"
#exit 0

echo "kafkaWrite: $cmd";
    eval $cmd

    if [[ -f "$outFile" ]]; then
        #if (( $cqm_publish )); then
        echo -n "Send to CQM "
        cat $outFile | grep '^OK'
        # if status of grep was non-zero - did not find OK dump entire output
        if [[ $? != 0 ]]; then
            cat $outFile 
        fi
        #fi
    else
        echo "No output from curl"
    fi

    if [[ -f "$errFile" ]]; then
        cat $errFile | sed -e 's/^/ERR: /'
    fi

    rm $jsonFile $outFile $errFile
}

############################################################################
############################################################################
function recordMetric() {
    local hasErrorBlock=0

    local testLevelPath=$1
    local testClass=$2

    local iterationNo=$3
    # time values not specified if <= 6 args
   if (( $# <= 6 )); then
        local startTimestamp=$(getCurrentFormattedTimestamp)
        local endTimestamp=$(getCurrentFormattedTimestamp)

        local metricName=$4
        local metricValue=$6

        if (( $# == 6 )); then
            declare -n list="$6"
            hasErrorBlock=1
        fi
    else
        local startTimestamp=$4
        local endTimestamp=$5

        local metricName=$6
        local metricValue=$7

        if (( $# == 8 )); then
            declare -n list="$8"
            hasErrorBlock=1
        fi
    fi

    # local variable
    local fromAppend=0
    
	local escapedTestLevelPath=$(dashEscapeString "$testLevelPath")

    ############################################################################
    # when streaming clear the current error data for the current testLevelPath
    # add the specified error messages and clear it again after processing
    ############################################################################
    if (( $cqm_streaming )); then
        x=1
        #errorStatsMap.put(escapedTestLevelPath, new ErrorStats(escapedTestLevelPath));
    fi

    #try {
        if [[ $hasErrorBlock ]]; then
            for i in "${!list[@]}"; do
                #record each error element $i in the list
                addError "${list[$i]}"
            done
        fi

        # copy default "_" location metrics to this testLevelPath as part of this recording
        local str="${metricCustomAttributeListMap["_"]}"
        
        setMetricCustomAttributeList ""
        metricCustomAttributeListMap["$escapedTestLevelPath"]="$str"

        _recordTestMetric "$fromAppend" "$escapedTestLevelPath" "$testClass" "$iterationNo" "$startTimestamp" "$endTimestamp" "$metricName" "$metricValue" "$cqm_priorityCode"
    #}
    #finally {
        # clear any custom metric data 
        setMetricCustomAttributeList ""

        # clear priorityCode after each call to recordMetric
        cqm_priorityCode=""

        ############################################################################
        # when streaming clear the current error data for the current testLevelPath
        # add the specified error messages and clear it again after processing
        ############################################################################
        if (( $cqm_streaming )); then 
            x=1
            #errorStatsMap.put(escapedTestLevelPath, new ErrorStats(escapedTestLevelPath));
        fi
    #}
}

############################################################################
############################################################################
function setEnvVarList() {

    cqm_metaData[envVarNameList]="$1"
}

############################################################################
############################################################################
function setProjectList() {
    declare -n list="$1"

    local key=""
    for key in "${!list[@]}"; do
        local value="${list[$key]}" 
        cqm_projectList[$key]="$value"
    done
}

############################################################################
############################################################################
function setReleaseEventList() {
    declare -n list="$1"

    local key=""
    for key in "${!list[@]}"; do
        local value="${list[$key]}" 
        cqm_releaseEventList[$key]="$value"
    done
}

############################################################################
############################################################################
function setInfrastructureList() {
    declare -n list="$1"

    local key=""
    for key in "${!list[@]}"; do
        local value="${list[$key]}" 
        cqm_infrastructureList[$key]="$value"
    done
}

############################################################################
############################################################################
function setCustomAttributeList() {
    declare -n list="$1"

    local key=""
    for key in "${!list[@]}"; do
        local value="${list[$key]}" 
        cqm_customAttributeList[$key]="$value"
    done
}

############################################################################
############################################################################
function setMetricCustomAttributeList() {

    if [[ $# != 1 ]]; then
        echo ERROR: ${FUNCNAME[0]} requires an argument
        echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
        exit 1
    fi

    if [[ -z "${1}" ]]; then
        #----------------------------------------
        # remove all entries from this assoc array
        #----------------------------------------
        # can't unset and redeclare array because
        # the unset affects the global var and the 
        # declare can only declare a local var
        #----------------------------------------
        for i in "${!metricCustomAttributeListMap[@]}"; do
            unset metricCustomAttributeListMap["$i"]
        done
    else
        #----------------------------------------
        # first 
        #----------------------------------------
        # remove all entries from this assoc array
        # can't unset and redeclare array because
        # the unset affects the global var and the 
        # declare can only declare a local var
        #----------------------------------------
        for i in "${!metricCustomAttributeListMap[@]}"; do
            unset metricCustomAttributeListMap["$i"]
        done

        #----------------------------------------
        # then copy data into it
        #----------------------------------------
        declare -n list="$1"
		local testLevelPath=$(getTestLevelPathFromTransactionStack)
        if [[ ${#testLevelPath} == 0 ]]; then
            testLevelPath="_"
        fi

        local entry="$(declare -p "${1}")"
        # rename assoc array variable in string storage format
        entry=${entry/${1}/metricAttributeList}

        # save the nested associative as a string in outer assoc array
        metricCustomAttributeListMap["$testLevelPath"]="$entry"
    fi

    return 0
}

############################################################################
# Sets OPTIONAL priorityCode 
############################################################################
function setPriorityCode() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
     exit 1
  fi
  if [[ -z "${1}" ]]; then
      echo ERROR: ${FUNCNAME[0]} argument must not be empty string
      exit 1
  else
    local stackDepth=0
    stackDepth=${#cqm_stack[@]}
    if [[ $stackDepth > 0 ]]; then 
        # last element on the stack
        local testLevelPath=$(getTestLevelPathFromTransactionStack)
        cqmPriorityMap["$testLevelPath"]="$1"
    else
        # set global value for recordMetric
        cqm_priorityCode=$1
    fi
  fi
}
############################################################################
# Gets OPTIONAL priorityCode 
############################################################################
function getPriorityCode() {
    local stackDepth=0
    stackDepth=${#cqm_stack[@]}
    if [[ $stackDepth > 0 ]]; then 
        # last element on the stack
        local testLevelPath=$(getTestLevelPathFromTransactionStack)
# @TODO test map contains element test around this next line see 1202 C.pm
        return cqmPriorityMap["$testLevelPath"]
    else
        # set global value for recordMetric
        return cqm_priorityCode
    fi
}


############################################################################
# @TODO addError not implemented
############################################################################
function addError() {

  if [[ $# != 1 ]]; then
      # just ignore call
      echo ERROR: ${FUNCNAME[0]} requires an argument
      echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
      exit 1
  fi

  if [[ -z "${1}" ]]; then
     echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     exit 1
  else
      # @TODO HOW ARE WE STORING ERRORS
      x=1
  fi
}

############################################################################
# Sets Publish client print option
############################################################################
function setPublish() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
     exit 1
  fi
  if [[ -z "${1}" ]]; then
     echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     exit 1
  else
     if [ "$1" = "true" -o "$1" = "True" -o  "$1" = "TRUE" -o "$1" = "1" ]; then
        cqm_publish=1
    else
        cqm_publish=0
    fi
  fi
}

############################################################################
# Sets cqm_SEQUENCE helper debugging aid option - adds sequence info to 
# metric_custom_attribute_list 
############################################################################
function setSequence() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
     exit 1
  fi
  if [[ -z "${1}" ]]; then
     echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     exit 1
  else
     if [ "$1" = "true" -o "$1" = "True" -o  "$1" = "TRUE" -o "$1" = "1" ]; then
        cqm_SEQUENCE=1
    else
        cqm_SEQUENCE=0
    fi
  fi
}

############################################################################
# Sets Publish client print option
############################################################################
function setPublishDir() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
     exit 1
  fi
  if [[ -z "${1}" ]]; then
     echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     exit 1
  else
      local outDir="$1"
      cqm_publishOutDir=$1
      if [[ ! -d "$outDir" ]]; then
          mkdir -p "$outDir"
      fi
  fi
}

############################################################################
# Sets Temp dir
############################################################################
function setTempDir() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
     exit 1
  fi
  if [[ -z "${1}" ]]; then
     echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     exit 1
  else
      local outDir="$1"
      cqm_metaData[tempDir]=$1
      if [[ ! -d "$outDir" ]]; then
          echo Specified temp directory '$outDir' does not exist
          exit 1
      fi
  fi
}

############################################################################
# Sets Verbose client print option
############################################################################
function setVerbose() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
     exit 1
  fi
  if [[ -z "${1}" ]]; then
     echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     exit 1
  else
     if [ "$1" = "true" -o "$1" = "True" -o  "$1" = "TRUE" -o "$1" = "1" ]; then
        cqm_verbose=1
    else
        cqm_verbose=0
    fi
  fi
}

############################################################################
# Sets Validate client print option
############################################################################
function setVerify() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
     exit 1
  fi
  if [[ -z "${1}" ]]; then
     echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     exit 1
  else
     if [ "$1" = "true" -o "$1" = "True" -o  "$1" = "TRUE" -o "$1" = "1" ]; then
        cqm_verify=1
    else
        cqm_verify=0
    fi
  fi
}

############################################################################
# Sets Debugging client print option
############################################################################
function setDebug() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
     exit 1
  fi
  if [[ -z "${1}" ]]; then
     echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     exit 1
  else
     if [ "$1" = "true" -o "$1" = "True" -o  "$1" = "TRUE" -o "$1" = "1" ]; then
        cqm_debug=1
    else
        cqm_debug=0
    fi
  fi
}

############################################################################
# Sets OPTIONAL topic option
############################################################################
function setTopic() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
     exit 1
  fi
  if [[ -z "${1}" ]]; then
     echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     exit 1
  else
    cqm_metaData[topic]=$1
  fi
}

############################################################################
# Sets OPTIONAL broker option
############################################################################
function setBroker() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
     exit 1
  fi
  if [[ -z "${1}" ]]; then
      echo ERROR: ${FUNCNAME[0]} argument must not be empty string
      exit 1
  else
      cqm_metaData[broker]=$1
  fi
}

############################################################################
# Sets OPTIONAL streaming
############################################################################
function setStreaming() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
     exit 1
  fi
  if [[ -z "${1}" ]]; then
      echo ERROR: ${FUNCNAME[0]} argument must not be empty string
      exit 1
  else
      cqm_streaming=$1
  fi
}

############################################################################
# Sets OPTIONAL retentionTime 
############################################################################
function setRetentionTime() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
     exit 1
  fi
  if [[ -z "${1}" ]]; then
      echo ERROR: ${FUNCNAME[0]} argument must not be empty string
      exit 1
  else
      # The bash implementation is not doing any input validation
      cqm_metaData[retentionTime]=$1
  fi
}


############################################################################
# Sets OPTIONAL segmentTypeCode 
############################################################################
function setSegmentTypeCode() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
     exit 1
  fi
#  if [[ -z "${1}" ]]; then
#      echo ERROR: ${FUNCNAME[0]} argument must not be empty string
#      exit 1
#  else
      cqm_segmentTypeCode=$1
#  fi
}

############################################################################
# Sets OPTIONAL segmentValue 
############################################################################
function setSegmentValue() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
     exit 1
  fi
  if [[ -z "${cqm_segmentTypeCode}" ]]; then
      echo ERROR: ${FUNCNAME[0]} Can''t set segmentValue if segmentTypeCode is not already set
      exit 1
  else
      cqm_segmentValue=$1
  fi
}

############################################################################
# Sets REQUIRED testName option
############################################################################
function setTestName() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
     exit 1
  fi
  if [[ -z "${1}" ]]; then
     echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     exit 1
  else
    cqm_metaData[testName]=$1
  fi
}

############################################################################
# Sets REQUIRED testInstanceName option
############################################################################
function setRunName() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
     exit 1
  fi
  if [[ -z "${1}" ]]; then
     echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     exit 1
  else
    cqm_metaData[runName]=$1
  fi
}

############################################################################
# Sets REQUIRED email option
############################################################################
function setEmail() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
     exit 1
  fi
  if [[ -z "${1}" ]]; then
     echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     exit 1
  else
    cqm_metaData[email]=$1
  fi
}

############################################################################
# Sets REQUIRED department option
############################################################################
function setDeptName() {
  if [[ $# != 1 ]]; then
     #echo ERROR: ${FUNCNAME[0]} requires an argument
     #exit 1
     cqm_metaData[department]=""
     return
  fi

  local department="$1"

  if [[ -z "${department}" ]]; then
     #echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     #exit 1
     cqm_metaData[department]=""
  else
    cqm_metaData[department]="$department"
    cqm_metaData[sourceSystem]="$department"
  fi
}

############################################################################
# Sets REQUIRED sourceSystem option - this is defined as the same as Dept
############################################################################
function setSourceSystem() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
     exit 1
  fi
  if [[ -z "${1}" ]]; then
     echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     exit 1
  else
    cqm_metaData[sourceSystem]=$1
    cqm_metaData[department]=$1
  fi
}

############################################################################
# Sets REQUIRED testStartTime option
############################################################################
function setTestStartTime() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
     exit 1
  fi
  if [[ -z "${1}" ]]; then
     echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     exit 1
  else
    cqm_metaData[testStartTime]=$1
  fi
}

############################################################################
# Sets Optional testEndTime option
############################################################################
function setTestEndTime() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
     exit 1
  fi
  if [[ -z "${1}" ]]; then
     echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     exit 1
  else
    cqm_metaData[testEndTime]=$1
  fi
}

############################################################################
# Sets OPTIONAL normalizeErrors option
############################################################################
function setNormalizeErrors() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
     exit 1
  fi
  if [[ -z "${1}" ]]; then
     echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     exit 1
  else
    cqm_metaData[normalize]=$1
  fi
}

############################################################################
# Sets OPTIONAL trace option
############################################################################
function setTrace() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
     exit 1
  fi
  if [[ -z "${1}" ]]; then
     echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     exit 1
  else
     if [ "$1" = "true" -o "$1" = "True" -o  "$1" = "TRUE" -o "$1" = "1" ]; then
        cqm_metaData[trace]=1
    else
        cqm_metaData[trace]=0
    fi
  fi
}

############################################################################
# Sets OPTIONAL product option
############################################################################
function setTestedProductName() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     exit 1
     #cqm_metaData[productName]=""
     #return
  fi

  local productName="$1"

  if [[ -z "${productName}" ]]; then
     #echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     #exit 1
     cqm_metaData[productName]=""
  else
    cqm_metaData[productName]="$product"
  fi
}

############################################################################
# Sets OPTIONAL product version number option
############################################################################
function setTestedProductVersionNumber() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     exit 1
     #cqm_metaData[productVersionNum]=""
     #return
  fi

  local productVersionNumber="$1"

  if [[ -z "${productVersionNum}" ]]; then
     #echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     #exit 1
     cqm_metaData[productVersionNum]=""
  else
    cqm_metaData[productVersionNum]="$productVersionNumber"
  fi
}

############################################################################
# Sets OPTIONAL product type code option
############################################################################
function setTestedProductTypeCode() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     exit 1
     #cqm_metaData[productTypeCode]=""
     #return
  fi

  local productTypeCode="$1"

  if [[ -z "${productTypeCode}" ]]; then
     #echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     #exit 1
     cqm_metaData[productTypeCode]=""
  else
    cqm_metaData[productTypeCode]="$productTypeCode"
  fi
}

############################################################################
# Sets OPTIONAL product shortcut option
############################################################################
function setTestedProduct() {
  if [[ $# != 3 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires 3 arguments
     exit 1
     #cqm_metaData[productName]=""
     #cqm_metaData[productVersionNum]=""
     #cqm_metaData[productTypeCode]=""
     #return
  fi

  setTestedProductName "$1"
  setTestedProductVersionNumber "$2"
  setTestedProductTypeCode "$3"
}

############################################################################
# Sets OPTIONAL userId option
############################################################################
function setUserId() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     exit 1
     #cqm_metaData[userId]=""
     #return
  fi

  local userId="$1"
  
  if [[ -z "${userId}" ]]; then
     #echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     #exit 1
     cqm_metaData[userId]=""
  else
    cqm_metaData[userId]="$userId"
  fi
}

############################################################################
# Sets OPTIONAL typeCode option
############################################################################
function setTypeCode() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     exit 1
     #cqm_metaData[typeCode]=""
     #return
  fi

  local typeCode="$1"
  
  if [[ -z "${typeCode}" ]]; then
     #echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     #exit 1
     cqm_metaData[typeCode]=""
  else
    cqm_metaData[typeCode]="$typeCode"
  fi
}

############################################################################
# Sets OPTIONAL description option
############################################################################
function setDescription() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     exit 1
     #cqm_metaData[description]=""
     #return
  fi

  local description="$1"
  
  if [[ -z "${description}" ]]; then
     #echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     #exit 1
     cqm_metaData[description]=""
  else
    cqm_metaData[description]="$description"
  fi
}

############################################################################
# Sets OPTIONAL resultURL option
############################################################################
function setResultURL() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     exit 1
     #cqm_metaData[resultURL]=""
     #return
  fi

  local resultURL="$1"
  
  if [[ -z "${resultURL}" ]]; then
     #echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     #exit 1
     cqm_metaData[resultURL]=""
  else
    cqm_metaData[resultURL]="$resultURL"
  fi
}

############################################################################
# Sets OPTIONAL resultCode option
############################################################################
function setResultCode() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     exit 1
     #cqm_metaData[resultCode]=""
     #return
  fi

  local resultCode="$1"
  
  if [[ -z "${resultCode}" ]]; then
     #echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     #exit 1
     cqm_metaData[resultCode]=""
  else
    cqm_metaData[resultCode]="$resultCode"
  fi
}

############################################################################
# Sets OPTIONAL containerName option
############################################################################
function setContainerName() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     exit 1
     #cqm_metaData[containerName]=""
     #return
  fi

  local containerName="$1"
  
  if [[ -z "${containerName}" ]]; then
     #echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     #exit 1
     cqm_metaData[containerName]=""
  else
    cqm_metaData[containerName]="$containerName"
  fi
}

############################################################################
# Sets OPTIONAL containerId option
############################################################################
function setContainerId() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     exit 1
     #cqm_metaData[containerId]=""
     #return
  fi

  local containerId="$1"
  
  if [[ -z "${containerId}" ]]; then
     #echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     #exit 1
     cqm_metaData[containerId]=""
  else
    cqm_metaData[containerId]="$containerId"
  fi
}

############################################################################
# Sets OPTIONAL productPlatformCode option
############################################################################
function setProductPlatformCode() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     exit 1
     #cqm_metaData[productPlatformCode]=""
     #return
  fi

  local productPlatformCode="$1"
  
  if [[ -z "${productPlatformCode}" ]]; then
     #echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     #exit 1
     cqm_metaData[productPlatformCode]=""
  else
    cqm_metaData[productPlatformCode]="$productPlatformCode"
  fi
}

############################################################################
# Sets OPTIONAL productPackageCode option
############################################################################
function setProductPackageCode() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     exit 1
     #cqm_metaData[productPackageCode]=""
     #return
  fi

  local productPackageCode="$1"
  
  if [[ -z "${productPackageCode}" ]]; then
     #echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     #exit 1
     cqm_metaData[productPackageCode]=""
  else
    cqm_metaData[productPackageCode]="$productPackageCode"
  fi
}

############################################################################
# Sets OPTIONAL promotionStage option
############################################################################
function setPromotionStage() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     exit 1
     #cqm_metaData[promotionStage]=""
     #return
  fi

  local promotionStage="$1"
  
  if [[ -z "${promotionStage}" ]]; then
     #echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     #exit 1
     cqm_metaData[promotionStage]=""
  else
    cqm_metaData[promotionStage]="$promotionStage"
  fi
}

############################################################################
# Sets OPTIONAL project option
############################################################################
function setProject() {
  if [[ $# != 1 ]]; then
     echo ERROR: ${FUNCNAME[0]} requires an argument
     exit 1
     #cqm_metaData[project]=""
     #return
  fi

  local project="$1"
  
  if [[ -z "${project}" ]]; then
     #echo ERROR: ${FUNCNAME[0]} argument must not be empty string
     #exit 1
     cqm_metaData[project]=""
  else
    cqm_metaData[project]="$project"
  fi
}

############################################################################
############################################################################
## Getters
############################################################################
############################################################################
function getDebug() {
    echo -n "$cqm_debug"
}

############################################################################
#
############################################################################
function getVerbose() {
    echo -n "$cqm_verbose"
}

############################################################################
#
############################################################################
function getVerify() {
    echo -n "$cqm_verify"
}

############################################################################
#
############################################################################
function getEnvVarList() {

    echo -n "${cqm_metaData[envVarNameList]}"
}

############################################################################
#
############################################################################
function getTrace() {
    echo -n "${cqm_metaData[trace]}"
}

############################################################################
#
############################################################################
function getEmail() {
    echo -n "${cqm_metaData[email]}"
}

############################################################################
#
############################################################################
function getTopic() {
    echo -n "${cqm_metaData[topic]}"
}

############################################################################
#
############################################################################
function getSourceSystem() {
    echo -n "${cqm_metaData[sourceSystem]}"
}

############################################################################
#
############################################################################
function getBroker() {
    echo -n "${cqm_metaData[broker]}"
}

############################################################################
#
############################################################################
function getTestName() {
    echo -n "${cqm_metaData[testName]}"
}

############################################################################
#
############################################################################
function getRetentionTime() {
    echo -n "${cqm_metaData[retentionTime]}"
}

############################################################################
#
############################################################################
function getRunName() {
    echo -n "${cqm_metaData[runName]}"
}

############################################################################
#
############################################################################
function getProductName() {
    echo -n "${cqm_metaData[productName]}"
}

############################################################################
#
############################################################################
function getProductVersionNumber() {
    echo -n "${cqm_metaData[productVersionNum]}"
}

############################################################################
#
############################################################################
function getProductTypeCode() {
    echo -n "${cqm_metaData[productTypeCode]}"
}

############################################################################
#
############################################################################
function getDeptName() {
    echo -n "${cqm_metaData[department]}"
}

############################################################################
#
############################################################################
function getUserId() {
    echo -n "${cqm_metaData[userId]}"
}

############################################################################
#
############################################################################
function getTypeCode() {
    echo -n "${cqm_metaData[typeCode]}"
}

############################################################################
#
############################################################################
function getDescription() {
    echo -n "${cqm_metaData[description]}"
}

############################################################################
#
############################################################################
function getResultURL() {
    echo -n "${cqm_metaData[resultURL]}"
}

############################################################################
#
############################################################################
function getResultCode() {
    echo -n "${cqm_metaData[resultCode]}"
}

############################################################################
#
############################################################################
function getContainerName() {
    echo -n "${cqm_metaData[containerName]}"
}

############################################################################
#
############################################################################
function getContainerId() {
    echo -n "${cqm_metaData[containerId]}"
}

############################################################################
#
############################################################################
function getPackagePlatformCode() {
    echo -n "${cqm_metaData[packagePlatformCode]}"
}

############################################################################
#
############################################################################
function getPackagePackageCode() {
    echo -n "${cqm_metaData[packagePackageCode]}"
}

############################################################################
#
############################################################################
function getPromotionStage() {
    echo -n "${cqm_metaData[promotionStage]}"
}

############################################################################
#
############################################################################
function getTestRunUniqueTimestamp() {
    echo -n "$(date +%Y%m%d%H%M)"
}

############################################################################
#
############################################################################
function getCurrentFormattedTimestamp() {
    echo -n "$(date +%Y%m%d%H%M%S%z)"
}

############################################################################
# Return time in milliseconds (if possible)
# date +%s returns seconds since epoch
# date +%N returns nano seconds
# date +%s%N returns seconds (concat with) nanoseconds as an integer
# The division by 1e9 converts it to seconds as a fraction including
# the millisecond resolution
# 'bc' is a unix command line calculator -l uses standard math library
# after going thru 'bc' the number has 20 digits after the decimal
# the ${now::-11} - is using trim from far right side 11 characters off 
# the string. The full syntax is ${var:start-position:length} if length is negative
# and start position is not specified it is a trim from right.
############################################################################
function getCurrentTimeInSeconds() {

    # date produces: 1595594201787564700 - concat seconds and nanoseconds
    local now=$(echo "$(date +%s%N)/1000000000"|bc -l)
    # bc produces: 1595594201.78756470000000000000 
    local now=${now::-11}
    # ::-11 produces: 1595594201.787564700 - down to nano second resolution
    echo -n $now
}

############################################################################
# returns hostname of system helper is running on
############################################################################
function getHostName() {
    local hostname=$(hostname)
    echo -n $hostname
}

############################################################################
# returns user name of user id running the helper code
############################################################################
function getUserName() {
    # does not work on windows
    local user=$(logname)
    if [[ ${#user} != 0 ]]; then
        echo -n $user
    else
        user=$(whoami)
        if [[ ${#user} != 0 ]]; then
            echo -n $user
        else 
            # the environment variable
            if [[ ${#USERNAME} != 0 ]]; then
                echo -n $USERNAME
            else 
                echo -n "unknown"
            fi
        fi
    fi

    # does not work on windows
}

############################################################################
# do final initialization - ensure all require fields are set. 
############################################################################
function initialize() {

    cqm_metaData[hostname]=$(getHostName)
    cqm_metaData[userId]=$(getUserName)

    local envVar
    local envValue
    local index=0

    if [ "${cqm_metaData[envVarNameList]}" == "*" ]; then
        #-------------------------------------------------------
        # read environment variables and captures them
        # escape all backslash characters in values
        #-------------------------------------------------------
        while read -r eVar; do
            IFS='=' read -r -a pair <<< $eVar
            envVar=${pair[0]}
            envValue=${pair[1]}
            # DO NOT PUT QUOTES AROUND THE sas_* - it breaks the partial match
            if [[ "$envVar" == sas_* ]]; then 
                doNothing=1
                #echo "SKIP Var=${envVar} ==== value ${envValue}"
            else
                # don't record empty values
                if [[ "$envVar" != "" ]]; then
                    cqm_envVarList["$index,0"]="$envVar"
                    cqm_envVarList["$index,1"]="$(escapeForJSon $envValue)"
                    ((index++))
                fi
            fi
        done <<< $(env)
    else 
        #-------------------------------------------------------
        # first read all envVars into map and then pull out
        # just the ones you want by name
        #-------------------------------------------------------
        while read -r eVar; do
            IFS='=' read -r -a pair <<< $eVar
            envVar=${pair[0]}
            envValue=${pair[1]}
            envMap["$envVar"]="$envValue"
        done <<< $(env)

        # Save just the requested envVars to the record list
        local index=0
        for envVar in ${cqm_metaData[envVarNameList]}; do
            envValue=${envMap[$envVar]}
            # don't record empty values
            if [[ "$envValue" != "" ]]; then
                cqm_envVarList["$index,0"]="$envVar"
                cqm_envVarList["$index,1"]="$(escapeForJSon $envValue)"
                ((index++))
                #echo $envVar = ${envValue}
            fi
        done
    fi 

    validate
    cqm_metaData[initialized]=1
}

############################################################################
# sets the static set of protocol options
############################################################################
function setDefaultProtocolOptions() {
    local isFullHeader=$1
    local originHost=$(getHostName)

    # empty the list
    #cqm_protocolOptionList=()

    # reset the contents
    cqm_protocolOptionList["0,0"]="helper_nm"
    cqm_protocolOptionList["0,1"]="bash"
    cqm_protocolOptionList["1,0"]="origin_host_nm"
    cqm_protocolOptionList["1,1"]="$originHost"
    cqm_protocolOptionList["2,0"]="trace_flg"
    cqm_protocolOptionList["2,1"]="$(booleanToString $trace)"
    cqm_protocolOptionList["3,0"]="full_header_flg"
    cqm_protocolOptionList["3,1"]="$(booleanToString $isFullHeader)"
    cqm_protocolOptionList["4,0"]="helper_version_no"
    cqm_protocolOptionList["4,1"]="${cqm_BASH_HELPER_VERSION_NUM}"
    cqm_protocolOptionList["5,0"]="streaming_flg"
    cqm_protocolOptionList["5,1"]="$(booleanToString $cqm_streaming)"
}

############################################################################
# returns boolean string equivalent value
############################################################################
function booleanToString() {
    local val=$1
    if [[ "$val" == "0" ]]; then
        echo false
    else
        echo true
    fi
}

############################################################################
# perform validation to ensure all require fields are set and consistent
############################################################################
function validate() {

    # when direct streaming to kafka exists we won't need this test for the 
    # streaming case
    if [[ ${#cqm_publishOutDir} == 0 ]]; then
        echo VALIDATION ERROR: publishDir is required
        exit 1
    fi

    if [[ ${cqm_metaData[version]} != "2" ]]; then
        echo VALIDATION ERROR: version [ ${cqm_metaData[version]} ] is not set to expected value of 2
        exit 1
    fi

    if [[ ${cqm_metaData[department]} = "" ]]; then
        echo VALIDATION ERROR: departmentName is required
        exit 1
    fi

    if [[ ${cqm_metaData[email]} = "" ]]; then
        echo VALIDATION ERROR: email is required
        exit 1
    fi

    if [[ ${cqm_metaData[sourceSystem]} = "" ]]; then
        echo VALIDATION ERROR: sourceSystem is required
        exit 1
    fi

    if [[ ${cqm_metaData[testName]} = "" ]]; then
        echo VALIDATION ERROR: testName is required
        exit 1
    fi

    if [[ ${cqm_metaData[runName]} = "" ]]; then
        echo VALIDATION ERROR: runName is required
        exit 1
    fi
}

############################################################################
# internal utility method for building JSON fragment for testPath
# this only escapes backslashes and already expects the input to the escaped for pipes
############################################################################
function buildTestLevels() {
    local escapedTestLevelPath=$1
    
    # using simple string form, the broker will have to split the string based up rules about delimiters
    local testLevels="\"test_level_path_txt\":  \"$(escapeForJSon $escapedTestLevelPath)\""

    echo -n $testLevels
}

###########################################################################|
# Utility function that replaces every occurrence of a pipe (|) with
# back slash pipe (\|). This is used to preserve the pipes in references to
# version numbers and such and not to treat the pipes as array split separators.
# This method accepts both of these string formats and ensures both convert
# to the format of the later (2nd one)
# 
# "TestName---Summary---Version 1|2"		// using --- to automatically escape pipes
# "TestName.Summary.Version 1\|2"			// manually escaping pipes
############################################################################
function dashEscapeString() {
    local raw="$1"
    raw=$(trim "$raw")

    # if raw contains both --- and | then escape the |'s by converting them to _
    # that will preserve the level depth when later splitting by '|' character
    if [[ "$raw" == *"---"* && "$raw" == *"|"* ]]; then
        raw=${raw//'|'/'\|'}
    fi
    raw=${raw//'---'/'|'}

    echo -n "$raw"
}

############################################################################
############################################################################
#function escapeBackSlashes() {
#    local was=$1
#
#    # this regex replaces a single '\' in the string with '\\'
#    #String is=was.replaceAll("\\\\", "\\\\\\\\")
#    local is=${was//'\'/'\\'}
#
#    echo -n "$is"
#}

############################################################################
# Utility function for escaping all the special characters that JSon is not
# allowed to transmit - those include: 
#   quote:      "
#   newline:    \n
#   tab:        \t
#   backslash:  \
############################################################################
#validated
function escapeForJSon() {
    local was=$1
    was="${was//'\'/'\\'}"
    was="${was//$'\n'/\\n}"
    was="${was//$'\t'/\\t}"
    was="${was//\"/\\\"}"

    echo -n "$was"
}

############################################################################
# Utility function that replaces every occurrence of a pipe (|) with
# back slash pipe (\|). This is used to preserve the pipes in references to
# version numbers and such and not to treat the pipes as array split separators
############################################################################
#validated
function escapePipe() {
    local was=$1
    # First replace
    #String is=was.replaceAll("\\|", "\\\\|")
    local is="${was//\|/\\|}"

    echo -n "$is"
}

############################################################################
# Utility function that replaces every occurrence of a backslash pipe (|) with
# just pipe (\|). This is used to remove escaping characters in the string
############################################################################
#validated
function unescapePipe() {
    local was=$1
    #local is=was.replaceAll("\\\\|", "|");
    local is="${was//\\|/|}"

    echo -n "$is"
}

############################################################################
# 
############################################################################
#validated
function getTestLevelPathFromTransactionStack() {

    local str=""
    local len=${#cqm_stack[@]}
    for (( i=0 ; i < $len ; i++ )); do
        if [[ $i != 0 ]]; then
            str+="|"
        fi
        str+=${cqm_stack[$i]}
    done

    echo -n $str
}

############################################################################
# Given the string array. Return as a testLevelPath pipe separated string
# excluding the last term. All parts are escaped before adding to the
# returned string
# @returns escaped testLevelPath
############################################################################
#validated
function getTestLevelParent() {
    local names=("$@")

    local str=""
    local len=${#names[@]}
    # parent is one less than actual length
    ((len--))
    for (( i=0 ; i < $len ; i++ )); do
        if [[ $i != 0 ]]; then
            str+="|"
        fi
        local part=${names[$i]}
        part=$(escapePipe "$part")
        str+=${part};
    done

    echo -n $str
}

############################################################################
# Because of subshell problem ie $(cmd) is run in a clone subshell and 
# can't modify the parent shells global variables upon return. The caller
# of push needs to call getTestLevelPathFromTransactionStack instead of
# using the return value.
############################################################################
#validated
function push() {
    local testLevel="$1"
    local esc=$(escapePipe "$testLevel")
    local len=0
    len=${#cqm_stack[@]}

    # call this before calling getTestLevelPathFromTransactionStack
    cqm_stack[$len]="$esc"
    local escapedTestLevelPath=$(getTestLevelPathFromTransactionStack)

#echo "PUSH($esc) : LEN=$len DEPTH=${#cqm_stack[@]}  PATH('$escapedTestLevelPath')" 1>&2
}

############################################################################
# Because of subshell problem ie $(cmd) is run in a clone subshell and 
# can't modify the parent shells global variables upon return. The caller
# of pop needs to call getTestLevelPathFromTransactionStack before calling
# pop instead of using the return value.
############################################################################
#validated
function pop() {
    local escapedTestLevel="$1"
    local escapedTestLevelPath=$(getTestLevelPathFromTransactionStack)
    local len=0
    local lastIndex=0

    len=${#cqm_stack[@]}
    let "lastIndex = len - 1"
    local last=${cqm_stack[$lastIndex]}

#echo "POP($escapedTestLevel) ?= LAST($last) LEN=$len LastIndex($lastIndex): DEPTH=${#cqm_stack[@]}  PATH('$escapedTestLevelPath')" 1>&2

    if [[ "$last" = "$escapedTestLevel" ]]; then
        unset cqm_iterationMap["$escapedTestLevelPath"]

        # pop - remove last item from stack
        #stack.remove(stack.size()-1);
        unset cqm_stack[$lastIndex]
    else 
        # if the last term does not match the argument testLevel then there
        # is a problem with the callers logic or a bug in the CQM Helper
        echo Popping $escapedTestLevel does not match value on stack 1>&2
        exit 1
        #echo "EXIT" 1>&2   # only around for testing in shell directly
    fi
}

############################################################################
# check if output buffer has exceeded the defined size limit and if so
# finish this payload and start another. This is to stay under the 
# kafka topics max payload size. 
############################################################################
function checkBufferFull() {
    #echo "FULL"
    if (( ! $cqm_streaming )); then
        # the errors need at least 1 metric to accompany them or
        # the code produces a END JSON fragment that is useless
        local len=${#cqm_jsonPayload}
        if (( $len > 0 && ($cqm_PENDING_ERROR_SIZE + $len) > $cqm_MAX_PAYLOAD_SIZE )); then
            echo -e "\nExceeded $cqm_MAX_PAYLOAD_SIZE splitting message\n"

            # If the endTime is already set and the payload gets too large
            # we temporarily clear the endTime while we call closeJSon()
            # so that the endTime does not end up in the intermediate payload.
            # but we restore it after the closeJSon() call.

            local end="$cqm_metaData[testEndTime]}"
            unset cqm_metaData[testEndTime]
            close 0
            cqm_metaData[testEndTime]=$end
        fi
    fi
}

############################################################################
# The only argument is the Name
############################################################################
function start()
{
    checkBufferFull

    local testPath=""
    local testClass=""
    if [[ $# != 2 ]]; then
        if [[ $# != 1 ]]; then
            echo ERROR: ${FUNCNAME[0]} requires 1 or 2 an arguments testPath, testClass
            echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
            exit 1
        else 
            # only testPath specified
            testPath="$1"
        fi
    else
        # both testPath and testClass specified
        testPath="$1"
        testClass="$2"
    fi

#echo "START TP='$testPath' CLZ='$testClass'"

    if [[ -z "${testPath}" ]]; then
        echo ERROR: ${FUNCNAME[0]} argument must not be empty string
        exit 1
    else
        #local escapedTestLevelPath=$(push "$testPath")
        push "$testPath"
        local escapedTestLevelPath=$(getTestLevelPathFromTransactionStack)

        local key=$escapedTestLevelPath
        if [[ $cqm_streaming == 0 ]]; then
            key=$GLOBAL_TESTLEVEL_PATH
        fi

#echo "CLASS MAP esc='$escapedTestLevelPath'"
        classMap[$escapedTestLevelPath]="$testClass"

        ###################################
        # @TODO - error stats logic here
        ###################################
        #ErrorStats erStats = errorStatsMap.get(key);
		#if ( erStats == null ) {
		#	erStats = new ErrorStats(key);
		#	errorStatsMap.put(key, erStats);
		#}
	    #	
		## true for both streaming and non-streaming cases
		#errorMapIdList.remove(escapedTestLevelPath);
        #
        ##System.out.println("CLEAR(start): "+escapedTestLevelPath+" erStats key="+key+" cqm_streaming = "+cqm_streaming);
		#if ( cqm_streaming ) {
		#	# when streaming 'nextErrorId' is per TestLevelName and must be reset
		#	erStats.clear();
		#}
        ###################################

        local startDateTime=$(getCurrentFormattedTimestamp)
        local startTimeSec=$(getCurrentTimeInSeconds)
      
        #########################################
        # must clear the priority setting as we enter a new block, if setPriority is
        # called it is then reset for this active start/end block. It is only cleared
        # upon reentry to this testLevelPath on a subsequent iteration
        #########################################
        cqmPriorityMap[$escapedTestLevelPath]=""
        cqmStartTimestampMap[$escapedTestLevelPath]=$startDateTime
        cqmStartEpochSecMap[$escapedTestLevelPath]=$startTimeSec

        # clear any previously saved end data
        cqmEndTimestampMap[$escapedTestLevelPath]=""
        cqmEndEpochSecMap[$escapedTestLevelPath]=""

        setMetricCustomAttributeList ""

        # return value from start never captured - this produces stray output 
        #echo -n $escapedTestLevelPath
    fi
}

############################################################################
# on any form of end* needs to clear the errorStatsMap and errorMapIdList for
# any entries deeper than the current entry. Those stacks have popped and
# by the time we end this current stack level there is no way to reach those
# prior levels in any meaningful way. There data has already been recorded
# elsewhere. So this is to remove all those children to prevent a memory
# leak
############################################################################
function endCleanup() {
    local escapedTestLevelPath=$1

    local key=$escapedTestLevelPath
    if [[ $cqm_streaming == 0 ]]; then
        key=$GLOBAL_TESTLEVEL_PATH
    fi

# @TODO Error cleanup
#    for ( String child : errorStatsMap.keySet() ) {
#        # must be a child of key but not key itself.
#        if ( child.startsWith(key) && !child.equals(key) ) {
#
#            ErrorStats erStats = new ErrorStats(child);
#            errorStatsMap.put(child, erStats);
#        }
#    }
#
#    # true for streaming and non-streaming cases
#    ArrayList<String> remove = new ArrayList<>();
#    for ( String child : errorMapIdList.keySet() ) {
#        # must be a child of key but not escapedTestLevelPath itself.
#        if ( child.startsWith(escapedTestLevelPath) && !child.equals(escapedTestLevelPath)) {
#            remove.add(child);
#        }
#    }
#    # to avoid concurrent mod exception - this remove is outside the above loop
#    for ( String child : remove ) {
#        errorMapIdList.remove(child);
#    }
}

############################################################################
#
# This signature is for implicitly recording "Elapsed Time" ONLY not some 
# arbitrary metric
#
############################################################################
function end() {
    if [[ $# != 1 ]]; then
        echo "ERROR: ${FUNCNAME[0]} requires an argument"
        echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
        echo ERROR: line: $(caller)
        exit 1
    fi
    local testLevel=$1
    local escapedTestLevel=$(escapePipe "$testLevel")
    local escapedTestLevelPath=$(getTestLevelPathFromTransactionStack)
    pop "$escapedTestLevel"

    local endDateTime=$(getCurrentFormattedTimestamp)
    local endTimeSec=$(getCurrentTimeInSeconds)

    local startDateTime=${cqmStartTimestampMap[$escapedTestLevelPath]}  
    local startTimeSec=${cqmStartEpochSecMap[$escapedTestLevelPath]}

    if [[ "$startTimeSec" == "" ]]; then
        echo "endRecordTime($escapedTestLevelPath) called but no corresponding start call was ever made" 1>&2
        return
    fi

    # don't use echo -n in this expression
    local timeInSeconds=$(echo "${endTimeSec} - ${startTimeSec}" | bc -l)

    cqmEndEpochSecMap[escapedTestLevelPath]=$endTimeSec
    cqmEndTimestampMap[$escapedTestLevelPath]=$endDateTime
	cqmElapsedTimeInSecMap[$escapedTestLevelPath]=$timeInSeconds

    checkBufferFull
    endCleanup $escapedTestLevelPath

    local metricName="Elapsed Time"

    if (( $cqm_debug != 0 )) ; then
        echo ${FUNCNAME[0]} StartDateTime    = $startDateTime
        echo ${FUNCNAME[0]} EndDateTime      = $endDateTime
        echo ${FUNCNAME[0]} StartTime        = $startTimeSec
        echo ${FUNCNAME[0]} EndTime          = $endTimeSec
        echo ${FUNCNAME[0]} Duration         = $timeInSeconds
    fi

    _append 0 "$escapedTestLevelPath" "$metricName" $timeInSeconds
    #internalEndAppend 0 "$testPath" "$metricName" "$metricValue"
}

############################################################################
# This signature is for recording metric (name and value) with previous start() method time block
############################################################################
function endRecordMetric() {

    if [[ $# != 3 ]]; then
       echo "ERROR: ${FUNCNAME[0]} requires 3 arguments (testPath, metricName, metricValue)"
       echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
       echo ERROR: line: $(caller)
       exit 1
    fi

    local testLevel=$1
    local metricName=$2
    local metricValue=$3

    local escapedTestLevel=$(escapePipe "$testLevel")
    local escapedTestLevelPath=$(getTestLevelPathFromTransactionStack)
    pop "$escapedTestLevel"

    local endDateTime=$(getCurrentFormattedTimestamp)
    local endTimeSec=$(getCurrentTimeInSeconds)

    local startDateTime=${cqmStartTimestampMap[$escapedTestLevelPath]}  
    local startTimeSec=${cqmStartEpochSecMap[$escapedTestLevelPath]}

    local timeInSeconds=$(echo "${endTimeSec} - ${startTimeSec}" | bc -l)

    cqmEndEpochSecMap[escapedTestLevelPath]=$endTimeSec
    cqmEndTimestampMap[$escapedTestLevelPath]=$endDateTime
	cqmElapsedTimeInSecMap[$escapedTestLevelPath]=$timeInSeconds

    checkBufferFull
    endCleanup $escapedTestLevelPath

    if (( $cqm_debug != 0 )) ; then
        echo ${FUNCNAME[0]} StartDateTime    = $startDateTime
        echo ${FUNCNAME[0]} EndDateTime      = $endDateTime
        echo ${FUNCNAME[0]} StartTime        = $startTimeSec
        echo ${FUNCNAME[0]} EndTime          = $endTimeSec
        echo ${FUNCNAME[0]} Duration         = $timeInSeconds
    fi

    _append 0 "$escapedTestLevelPath" "$metricName" "$metricValue"
}

############################################################################
# This signature is for recording metric (name and value) with the same time block as the previous end*() method call
############################################################################
function appendRecordMetric() {
    if [[ $# != 3 ]]; then
       echo "ERROR: ${FUNCNAME[0]} requires 3 arguments (testPath, metricName, metricValue)"
       echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
       echo ERROR: line: $(caller)
       exit 1
    fi

    local testLevel="$1"
    local metricName="$2"
    local metricValue="$3"

    # temporarily push this testLevel onto existing stack to construct
    # previous path and record metrics associated with that context
    local escape=$(escapePipe "$testLevel")
    #try {
        # push will escape $testLevel so don't do it first here
        push "$testLevel"
        local escapedTestLevelPath=$(getTestLevelPathFromTransactionStack)
        # do not try to combine this method and the _append method
        # since the _append method is used by all the methods above
        _append 1 "$escapedTestLevelPath" "$metricName" "$metricValue"
    #}
    #finally {
        pop "$escape"
    #}
}

############################################################################
# internal common method called by end, endRecordTime and append methods
############################################################################
function _append() {
    if [[ $# != 4 ]]; then
       echo "ERROR: ${FUNCNAME[0]} requires 4 arguments (flag, testPath, metricName, metricValue)"
       echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
       echo ERROR: line: $(caller)
       exit 1
    fi
    
    local fromAppend=$1
    local escapedTestLevelPath=$2
    local metricName=$3
    local metricValue=$4

    local hdr=""
    if [[ $fromAppend == 1 ]]; then
        hdr="timer Append "
    else 
        hdr="timer End "
    fi

    local startTime=${cqmStartTimestampMap[$escapedTestLevelPath]}
    if [[ "$startTime" == "" ]]; then
        echo "$hdr ($escapedTestLevelPath) called but no corresponding start call was ever made" 1>&2
        return
    fi
    
    local endTime=${cqmEndTimestampMap[$escapedTestLevelPath]}
    if [[ "$endTime" == "" ]]; then
        # this will ALWAYS only happen if append is called after start without end call first
        echo "$hdr ($escapedTestLevelPath) called but no corresponding end call was ever made" 1>&2
        return
    fi

    local testClass=${classMap[$escapedTestLevelPath]}
    local notAppend=$(echo "! ${fromAppend}" | bc -l)
    ########################################################
    # Can't use this because it subshells and you can't 
    # modify the memory of this shell
    ########################################################
    #local iterationNo=$(getIteration "$escapedTestLevelPath" "$notAppend")
    ########################################################
    # I hate bash - I must use return and check $? to get
    # the value and hope there is not a 256 (1 byte) size
    # limit
    ########################################################
    getIteration "$escapedTestLevelPath" "$notAppend"
    ########################################################
    # get return value from above function call
    ########################################################
    local iterationNo=$?
    local priority=${cqmPriorityMap["$escapedTestLevelPath"]}

    _recordTestMetric $fromAppend "$escapedTestLevelPath" "$testClass" "$iterationNo" "$startTime" "$endTime" "$metricName" "$metricValue" "$priority"
}

############################################################################
# The lowest level recording API. This is responsible for formatting all 
# result data and constructing the JSON string.
############################################################################
function _recordTestMetric() {

    if [[ $# != 9 ]]; then
       echo "ERROR: ${FUNCNAME[0]} requires 9 arguments (fromAppendFlag,testLevelPath,testClass,$iterationNum, startTime, endTime, metricName, metricValue, priority) "
       echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
       echo ERROR: line: $(caller)
       exit 1
    fi

    local fromAppend=$1
    local escapedTestLevelPath=$2
    local testClass=$3

    local iterationNo=$4
    local startTimestamp=$5
    local endTimestamp=$6

    local metricName=$7
    local metricValue=$8
    local priority=$9
    
    validate

    local message=""
    
    # the cqm_PENDING_WRITE is the JSON list terminator and we want to
    # defer adding it until we are not appending, that way all the 
    # appends are in the same list as the original recorded metric
    if (( ! $cqm_streaming && ! $fromAppend && ${#cqm_PENDING_WRITE} != 0 )); then
        message+=$cqm_PENDING_WRITE
        cqm_PENDING_WRITE=""
    fi

    local isFullHeader=1
    if (( $cqm_streaming )); then
        isFullHeader=$cqm_isFirst;	# full header is same as isFirst
    else
        isFullHeader=1;		# when not streaming, we always send a full header
    fi

    # sets static list of protocol options plus the varying value for fullHeader
    setDefaultProtocolOptions $isFullHeader

    # append only appends a metric to test_metric_list array in JSON
    if (( ! $fromAppend || $cqm_streaming || $cqm_isFirst )); then 
        if (( $cqm_streaming || $cqm_isFirst )); then 
            # build the test level names
            local metaData=$(buildMetaData $cqm_isFirst)
            local secondaryData=""

            local customAttributeListStr=$(customAttributeListToString " " "$(declare -p cqm_customAttributeList)")
            local protocolOptionListStr=$(protocolOptionListToString " " "$(declare -p cqm_protocolOptionList)")

            local errorRunListStr=""

            if (( $cqm_streaming )); then
                x=1
#                errorRunListStr = errorRunListToString(escapedTestLevelPath, false);
            fi

            if (( $cqm_isFirst )); then
                local projectListStr=$(projectListToString "$(declare -p cqm_projectList)")
                local releaseEventListStr=$(releaseEventListToString "$(declare -p cqm_releaseEventList)")
                local infrastructureListStr=$(infrastructureListToString "$(declare -p cqm_infrastructureList)")
                local envVarListStr=$(envVarListToString "\t" "$(declare -p cqm_envVarList)")

                secondaryData=""
                secondaryData+="$(notEmptyArray "" "project_list"  "$projectListStr")"
                secondaryData+="$(notEmptyArray "" "release_event_list" "$releaseEventListStr")"
                secondaryData+="$(notEmptyArray "" "infrastructure_list" "$infrastructureListStr")"
                secondaryData+="$(notEmptyArray "" "env_var_list" "$envVarListStr")"

                # both error_run_list and custom attributes needed for all messages
                secondaryData+="$(notEmptyObject "" "custom_test_run_attribute_list" "$customAttributeListStr")"
                secondaryData+="$(notEmptyObject "" "protocol_option_list" "$protocolOptionListStr")"
                
                # for non-streaming case we write at the end with end time
                # the cqm_isFirst flag above lets the non-streaming case get in here once
                if (( $cqm_streaming )); then
                    secondaryData+="$(notEmptyArray "" "error_run_list" "$errorRunListStr")"
                fi
            else 
                x=1
                secondaryData=""
                    # both error_run_list and custom attributes needed for all messages
                    #secondaryData+=$(notEmptyObject "" "custom_test_run_attribute_list" $customAttributeListStr)
                    secondaryData+="$(notEmptyObject "" "protocol_option_list" "$protocolOptionListStr")"
                    
                # but error_run_list is included in header of streaming messages and footer of non-streaming messages
                if [[ $cqm_streaming ]]; then
                    secondaryData+="$(notEmptyArray "" "error_run_list" "$errorRunListStr")"
                fi
            fi

            message+="{"
            message+="$metaData\n"
            message+="$secondaryData"
            message+="\"test_result_list\": [\n"
        fi

        local testLevels=$(buildTestLevels $escapedTestLevelPath)
        
        # not applicable for numeric and boolean values, but could apply to string values
        local metricValue=$(escapeForJSon $metricValue)
        if (( ! $cqm_streaming && ! $cqm_isFirst )); then
            message+=",\n"
        fi
        
#        TreeSet<Integer> errorIdList = errorMapIdList.get(escapedTestLevelPath);
#        
#        if ( errorIdList != null ) {
#            for ( Integer errorId : errorIdList ) {
#                Integer count = PENDING_ERROR_ID_MAP.get(errorId);
#                if ( count == null ) {
#                    count = new Integer(0);
#                    PENDING_ERROR_ID_MAP.put(errorId,count);
#                }
#
#                PENDING_ERROR_ID_MAP.put(errorId, PENDING_ERROR_ID_MAP.get(errorId) + 1);
#            }
#        }
#
#        String errorIdListStr = errorIdList != null ? errorIdList.toString() : null;
        if [[ ${#escapedTestLevelPath} == 0 ]]; then
            escapedTestLevelPath="_"
        fi

        local customMetricAttributeListStr=""
        if (( ${#metricCustomAttributeListMap[@]} != 0 )); then
            local customEntry="${metricCustomAttributeListMap["$escapedTestLevelPath"]}"

            if (( ${#customEntry} != 0 )); then
                # this eval defines metricAttributeList assoc array variable
                eval "$customEntry"

                customMetricAttributeListStr=$(customAttributeListToString "\t\t" "$(declare -p metricAttributeList)")
            fi
        fi

        local protocolOptionListStr=""
        if (( $cqm_SEQUENCE )); then 
            declare -A protocolOptionList=()
            protocolOptionList["0,0"]="sequence"
            protocolOptionList["0,1"]="$cqm_publishSequenceNumber"
            protocolOptionListStr="$(keyValueListToString "\t\t" "$(declare -p protocolOptionList)")"
        fi

        cqm_isFirst=0	# change this after building the first header block message

        message+="\t{\n"
        message+="\t$testLevels,\n"
        message+="$(notEmptyScalar "\t"  "test_class_nm"  "$testClass")"
        message+="$(notEmptyArray  "\t"  "test_metric_error_id_list"  "$errorIdListStr")"
        message+="$(notEmptyObject "\t"  "custom_test_metric_attribute_list"  "$customMetricAttributeListStr")"
        message+="$(notEmptyObject "\t"  "test_level_protocol_option_list"  "$protocolOptionListStr")"
        message+="$(notEmptyScalar "\t"  "test_metric_priority_cd"  "$priority")"
        message+="$(notEmptyScalar "\t"  "test_metric_segment_val"  "$cqm_segmentValue")"
        message+="\t\"test_metric_iteration_no\": $iterationNo,\n"
        message+="\t\"test_metric_start_dttm\": \"$startTimestamp\",\n"
        message+="\t\"test_metric_end_dttm\":   \"$endTimestamp\",\n"
        message+="\t\"test_metric_list\": [\n";

        # minimal writes for comparing results of Streaming vs non-streaming versions
#        if [[ System.getProperty("SHOW_ERROR_MAPPING",null) != null ]]; then
#            String key = !cqm_streaming ? GLOBAL_TESTLEVEL_PATH : escapedTestLevelPath;
#            System.out.println( String.format("Seq=%02d it=%02d: %-45s '%-20s' eIdL=%-9s %s",
#                cqm_publishSequenceNumber,
#                iterationNo,
#                escapedTestLevelPath,
#                metricName,
#                errorIdListStr == null ? "" : errorIdListStr,
#                errorIdToMessage(key,errorIdList)
#                )
#            ); 
#        fi
    else 
        message+=",\n"
    fi
    
    message+="\t\t{\t"
        message+="\"test_metric_nm\":  \"$metricName\",\t"
        message+="\"test_metric_val\": \"$metricValue\"\t"
    message+="}"

    if (( $cqm_streaming )); then

        message+="\n\t]\n"	# end individual metric list
        message+="\t}"	    # end metric
        message+="\n]\n"	# end 'test_result_list'
        message+="}\n"	    # end JSON
    else 
        # The closing test_metric_list "]}" need to be added after last append and before next action
        # and for the non-streaming case are added to a PENDING write buffer to be added at the right time
        cqm_PENDING_WRITE="\n\t]\n"
        cqm_PENDING_WRITE+="\t}"
    fi
    
    cqm_jsonPayload+="$message"

    if (( $cqm_streaming )); then
        publish
    fi
}

############################################################################
# This method is a wrapper around the KafkaHelper which actually transmits
# the JSON payload
############################################################################
function publish() {

    local msg="$cqm_jsonPayload"
    local len=${#msg};  # length of msg string

    # option -p on helper does this
    # the cqm_publish will write to the screen
    if (( $cqm_publish )); then
        # must escape strings that need to preserve \\ characters but not \n which
        echo -e ${msg//'\\'/'\\\\'}
    fi

    # at some point we may add streaming directly to kafka - right now it 
    # streams to separate input files

    #echo -e "\n\nNEW FILE $cqm_publishSequenceNumber - use [-p] to print each message to screen\n"
    # report call to publish to show in api tracing output
#    echo "*publish" 1>&2

    # open new file for each message
    local outFile="$cqm_publishOutDir/sample$cqm_publishSequenceNumber.json"
    echo -e ${msg//'\\'/'\\\\'} > "$outFile"

    # apparently the msg contains \n in escaped form and not as literals. need to expand those for transmission
    # but we need to escape the \ characters
    msg="$(echo -e ${msg//'\\'/'\\\\'})"
    kafkaWrite "$msg"

    ((cqm_publishSequenceNumber++))

    # clear cqm_jsonPayload for next message
    cqm_jsonPayload=""
    
    # empty the pending errorId list each time JSON is written
    #PENDING_ERROR_ID_MAP.clear
}

############################################################################
# close(1) This is called (primarily by non-streaming case) to process any pending
#JSON data prior to the application ending or when the payload has reached
#the size limit and to transmit that portion and reset for the next payload
# ie trap on exit
############################################################################
# close(0) Internal method called when a file must be closed and a new JSON fragment
# generated
############################################################################
function close() {
    local isLast=$1
    
    #try {
        # record test end time stamp
        # close & flush file 
        local message=""

        # if endTime not set by user - use current time
        local useTestEndTime="${cqm_metaData[testEndTime]}"

        # square brackets apparently let you test for string is empty string
        # NOTE: This only defaults the value for the very last record ie [isLast == 1]
        # and does not output for the streaming case
        # NOTE: also if we need to suppress the endtime for subshells - this is 
        # where the hook would go
        if [[ $isLast && (${#useTestEndTime} == 0 || "${useTestEndTime}" == "0") ]]; then
            useTestEndTime="$(getCurrentFormattedTimestamp)"
        fi
        
        # send final message with test end time
        if (( $cqm_streaming )); then
            local metaData="$(buildMetaData $cqm_isFirst)"

            #String customAttributeListStr = customAttributeListToString("\t",cqm_customAttributeList);
            local protocolOptionListStr="$(protocolOptionListToString "\t" "$(declare -p cqm_protocolOptionList)")"

            message="{"
            message+="$metaData\n"

            # only include test_run_end_dttm in streaming when this is the last record to be written
            if [[ $isLast ]]; then
                message+="\"test_run_end_dttm\": \"$useTestEndTime\",\n"
            fi
            message+="$(notEmptyObject ""  "protocol_option_list"  "$protocolOptionListStr")"
            message+="\"test_result_list\": [\n"
            message+="]\n"	# end 'test_result_list'
            message+="}\n"	# end JSON
        else 
            #---------------------------------------------------------------------------
            # protect against early termination triggering bad transmit data
            # if both the payload and the pending buffers are empty do NOT
            # proceed to send the message
            #---------------------------------------------------------------------------
            if (( ${#cqm_jsonPayload} == 0 )); then
                # no partial message to finish
                return;
            fi

            if (( ${#cqm_PENDING_WRITE} != 0 )); then
                message+="$cqm_PENDING_WRITE"
                cqm_PENDING_WRITE=""
            fi

            # Add end of JSON string - uncomment this when we support error messages
            #String errorRunListStr="$(errorRunListToString(GLOBAL_TESTLEVEL_PATH, $isLast))"
            local errorRunListStr=""
            
            local endTime="$(notEmptyScalar "" "test_run_end_dttm"  $useTestEndTime 0)"
            local comma=0
            # when/if we add error support to bash then uncomment this section
            #if (( ${#endTime} != 0 )); then 
            #    comma=1
            #fi

            if (( $isLast != 0 )); then
                message+="\n],\n"	# end 'test_result_list'
                message+=$(notEmptyArray "" "error_run_list" "$errorRunListStr" $comma)
                message+="$endTime"
                message+="}\n";	    # end JSON
            else
                local append=""
                local v="$(trim "$errorRunListStr")"
                if [[ ${#v} != 0 ]]; then
                    append=","
                fi
                message+="\n]$append\n"	# end 'test_result_list'
                message+=$(notEmptyArray "" "error_run_list" "$errorRunListStr" 0)
                message+="}\n";	    # end JSON
            fi
        
            # flush file and close
        fi

        cqm_jsonPayload+="$message\n"

        publish
        
        # reset buffer - in case this was a split call
        cqm_jsonPayload=""
        
    #}
    #finally {
        cqm_isFirst=1
    #}
    if (( $isLast != 0 )); then
        # remove trap for process exit - since we were called with the isLast flag
        trap - EXIT
    fi
}
	
############################################################################
# above method with ability to control trailing comma
############################################################################
function notEmptyScalar() {
    local indent="$1"
    local name="$2"
    local value="$3"
    local comma=1

    if [[ $# == 4 ]]; then
        comma=$4
    fi

    value="$(trim "$value")"

    hasComma=""
    if [[ $comma != 0 ]]; then
        hasComma=","
    fi
    if [[ ${#value} != 0 ]]; then
        echo "$indent\"$name\": \"$value\"$hasComma\n";
        return
    fi
    echo "";
}

############################################################################
# Used to optionally include an Array value into a JSON string being built
# functionally identical to notEmptyObject but named differently for documentation
# reasons. The value object is a properly formatted JSON array
############################################################################
# optionally can pass control for trailing comma
############################################################################
function notEmptyArray() {
    local indent="$1"
    local name="$2"
    local value="$3"
    local comma=0

    if [[ $# == 4 ]]; then
        comma="$4"
    fi

    value="$(trim "$value")"

    hasComma=""
    if [[ $comma ]]; then
        hasComma=","
    fi
    if [[ ${#value} != 0 ]]; then
        echo "$indent\"$name\": $value$hasComma\n";
        return
    fi
    echo ""
}

############################################################################
# Used to optionally include an Object value into a JSON string being built
# functionally identical to notEmptyArray but named differently for documentation
# reasons. The value object is a properly formatted JSON object
############################################################################
function notEmptyObject() {
    local indent=$1
    local name=$2
    local value=$3

    value="$(trim "$value")"

    # strip white space characters in increments
    local test="$value"
    local test2="${test//'\t'/}"
    local test3="${test2//'\n'/}"
    local test4="${test3//' '/}"

    if [[ "${test4}" = "{}" ]]; then
        echo -n ""
        return
    fi

    if [[ ${#value} != 0 ]]; then
        echo -n "$indent\"$name\": $value,\n";
        return
    fi
    echo -n ""
}

############################################################################
# Used to optionally include an Object value into a JSON string being built
# functionally identical to notEmptyArray but named differently for documentation
# reasons. The value object is a properly formatted JSON object
############################################################################
function nonZeroInteger() {
    local indent=$1
    local name=$2
    local value=$3

    value="$(trim "$value")"

    # strip white space characters in increments
    local test="$value"
    local test2="${test//'\t'/}"
    local test3="${test2//'\n'/}"
    local test4="${test3//' '/}"

    # if zero return empty
    if [[ "${test4}" = "0" ]]; then
        echo -n ""
        return
    fi

    # non-zero return value
    if [[ ${#value} != 0 ]]; then
        echo -n "$indent\"$name\": $value,\n";
        return
    fi
    echo -n ""
}

############################################################################
# internal utility method for building JSON fragment for key meta data
############################################################################
function buildMetaData() {
    local first=$1

    # required fields for all messages
    local metaData=""
        metaData+="\n"
        metaData+="\"test_schema_ver_no\": \"${cqm_metaData[version]}\",\n"
        metaData+="\"support_email_id\":   \"${cqm_metaData[email]}\",\n"
        metaData+="\"test_nm\": \"${cqm_metaData[testName]}\",\n"
        metaData+="\"test_run_nm\": \"${cqm_metaData[runName]}\",\n"
        metaData+="\"retention_tm\": \"${cqm_metaData[retentionTime]}\",\n"
        metaData+="$(notEmptyScalar ""  "test_segment_type_cd"  "$cqm_segmentTypeCode")"
        metaData+="\"test_run_start_dttm\": \"${cqm_metaData[testStartTime]}\",\n"
        metaData+="\"department_nm\": \"${cqm_metaData[department]}\""
    
    # this section is only required in the first block of streaming data
    if [[ $first ]]; then
        metaData+=",\n"
        metaData+=$(notEmptyScalar "" "test_run_end_dttm" "${cqm_metaData[testEndTime]}")
        metaData+=$(notEmptyScalar "" "test_type_cd" "${cqm_metaData[typeCode]}")
        metaData+=$(notEmptyScalar "" "test_desc" "${cqm_metaData[description]}")
        metaData+=$(notEmptyScalar "" "test_result_url_txt" "${cqm_metaData[resultsUrl]}")
        metaData+=$(notEmptyScalar "" "test_result_cd" "${cqm_metaData[resultCode]}")
        metaData+=$(notEmptyScalar "" "test_container_nm" "${cqm_metaData[containerName]}")
        metaData+=$(notEmptyScalar "" "test_container_id" "${cqm_metaData[containerId]}")
        metaData+=$(notEmptyScalar "" "product_platform_cd" "${cqm_metaData[product_platform_cd]}")
        metaData+=$(notEmptyScalar "" "product_pacakge_cd" "${cqm_metaData[product_pacakge_cd]}")
        metaData+=$(notEmptyScalar "" "promotion_stage_cd" "${cqm_metaData[promotion_stage]}")
        metaData+=$(notEmptyScalar "" "tested_product_nm" "${cqm_metaData[productName]}")
        metaData+=$(notEmptyScalar "" "tested_product_version_no" "${cqm_metaData[productVersionNumber]}")
        metaData+=$(notEmptyScalar "" "tested_product_type_cd" "${cqm_metaData[productTypeCode]}")
        metaData+=$(notEmptyScalar "" "user_id" "${cqm_metaData[user]}")
        metaData+="\n"
    else
        metaData+=",\n"
    fi

    echo $metaData
}

############################################################################
# this removes leading and trailing spaces (oddly enough)
############################################################################
function trim() {
    local str=$1
    str=$(echo $str)
    echo $str
}

############################################################################
# Utility function for splitting testLevelPath that allows pipes (|)s
# to be both the split character and to be escaped. The alternative split
# character sequence is --- which is converted to '|'s if found.
# This returns an array of Strings split on either --- or raw pipe (|)
# if \| (back slash pipe) is found it will be preserved
#
# This first replaces any escaped |'s with FormFeed \f character. Then
# replaces any --- with | if found. It then attempts to remove any repeating
# ||||'s if found and replace with single pipe. It attempts 10 times.
# It splits string on literal '|' character. Lastly, it goes thru the
# resulting pieces and replaces FormFeed with literal '|' character if present
###########################################################################
# validated
function splitTestPath() {
    local was=$1
    
    was="$(trim "$was")"
    if [[ "$was" == "" ]]; then
        echo ""
        return
    fi
    
    # if string contains double backslash characters replace with single
    was=${was//\\\\/\\}
    
    local reverseSubstitute=0
    # if string contains slash pipe, then replace all occurrences with FormFeed character
    # then if regular pipes exist it will be safe to split on them
    if [[ $was =~ ^.*\\|.*$ ]]; then
        reverseSubstitute=1
        was=$(echo ${was} | sed 's/\\|/\f/g')
    fi
    
    # once escaped pipes have been replaced. replace --- with .
    # so later only need to split on .
    if [[ $was =~ ^.*---.*$ ]]; then
        was=${was//---/|}
    fi

    # if multiple pipes (|) end up next to each other
    # repeat substituting 1 pipe for 2, attempt up to 10 times
    local max=10
    while [[ was =~ ^.*\|\|.*$ && $max > 0 ]]; do
        ((max--))
        was=${was//||/|}
    done

    # array
    local ar=()
    # does string contain any literal pipes
    if [[ $was =~ ^.*\|.*$ ]]; then
        # read array from string using '|' as separator
        IFS='|' read -ra ar <<< "$was"
    else 
        # no split character, just return original value as a single element array
        ar[0]=$was
    fi

    # if we replaced slash pipe with FormFeed characters above undo the process and 
    # replace them with slash pipe now
    if [[ $reverseSubstitute == 1 ]]; then
        local len=${#ar[@]}
        for (( i = 0; i < $len ; i++ )) ; do
            # When converting to the array format, the escaped pipes can have the escapes removed.
            # This replacement has the side effect un UNEscaping the DOT which
            # is the intended Array representation.
            #if [[ ar[i].contains(LITERAL_REPLACE) ]]; then
                ar[i]=$(echo ${ar[i]} | sed 's/\f/|/g')
            #fi
        done
    fi

    echo "${ar[@]}"
}

###############################################################################
# This method returns the iteration number for the given testLevelPath and 
# the flag advance is used to indicate whether as a side effect of this call 
# it should increment the iteration number for the next call.
# 
# This method uses a prefix incrementation, ie the iteration number in the 
# childMap is initialized to -1. When the first call comes in the value is
# incremented and 0 is returned. That would happen if an (end/endRecordTime)
# call were made. If a an 'append' call is made, the advance flag is false
# and the incrementation does not occur, using the previous value which is the
# value used by the previous 'end/endRecord/append' call. 
###############################################################################
function getIteration() {

    local escapedTestLevelPath=$1
    local advance=$2

    # this split method is needed to account for \| and other
    # special cases found in the string
    local path=$(splitTestPath "$escapedTestLevelPath")
    local len=${#path[@]}
    local parent=$(getTestLevelParent "${path[@]}") # note arg will need "${x[@]}" splat syntax
    # decrement len prior to indexing child
    ((len--))
    local child=${path[len]}

    #---------------------------------------------------------------------------
    # if parent is null use "_"
    #---------------------------------------------------------------------------
    if (( ${#parent} == 0 )); then
        parent="_"
    fi
    
    #---------------------------------------------------------------------------
    # Essentially trying to mimic a map<parent(testLevelPath), map<child(testLevelPath),iteration>>
    #---------------------------------------------------------------------------
    local childMapEntry="${cqm_iterationMap["$parent"]}"
    if (( ${#childMapEntry} == 0 )); then
        # was not found, create new empty map and assign
        declare -A childMap=();
        local entry="$(declare -p childMap)"
        cqm_iterationMap["$parent"]="$entry"
    else
        # this eval defines childMap assoc array variable
        declare -A childMap=();
        eval "$childMapEntry"
    fi

    local iteration=0

    iteration="${childMap["$child"]}"

    # if iteration is zero length - wasn't there
    if (( ${#iteration} == 0 )) ; then
        iteration=-1
        childMap["$child"]=$iteration
    fi

    if (( $advance )); then
        local old=${childMap["$child"]} 
        local new=$(( $old + 1 ))
        childMap["$child"]="$new"
        local entry="$(declare -p childMap)"
        cqm_iterationMap["$parent"]="$entry"                    # 
    fi

    # give post incrementation value, so that append 
    # picks up using the same iteration value
    iteration=${childMap["$child"]}
    
    ########################################################
    # I hate bash - I must use return and check $? to get
    # the value and hope there is not a 256 (1 byte) size
    # limit
    ########################################################
    return $iteration
}

###########################################################################
###########################################################################
# private Integer getIteration(String escapedTestLevelPath, boolean advance) {
#     // this split method is needed to account for \| and other
#     // special cases found in the string
#     String path[] = splitTestPath(escapedTestLevelPath);
#     String parent = getTestLevelParent(path);
#     String child = path[path.length-1];
#     
#     HashMap<String,Integer> 	childMap 	= iterationMap.get(parent);
#     if ( childMap == null ) {
#         childMap = new HashMap<>();
#         iterationMap.put(parent, childMap);
#     }
# 
#     Integer iteration = childMap.get(child);
#     if ( iteration == null ) {
#         iteration = -1;
#         childMap.put(child, iteration);
#     }
# 
#     if ( advance ) {
#         childMap.put(child, childMap.get(child) + 1);
#     }
# 
#     // give post incrementation value, so that append 
#     // picks up using the same iteration value
#     iteration = childMap.get(child);
#     
#     return iteration;
# }

###############################################################################
# internal utility method for building JSON fragment for infrastructure list array
#
# The infrastructure list is a list of (name,type) pairs, of which either may be
# null but not both
###############################################################################
function infrastructureListToString() {
    eval "declare -A list="${1#*=}

    echo -n $(listToString "$(declare -p list)" "infrastructure_nm" "infrastructure_type_cd") 
}

###############################################################################
# internal utility method for building JSON fragment for infrastructure list array
#
# The infrastructure list is a list of (name,type) pairs, of which either may be
# null but not both
###############################################################################
function projectListToString() {
    eval "declare -A list="${1#*=}

    echo -n $(listToString "$(declare -p list)" "project_id" "project_type_cd") 
}

###############################################################################
# internal utility method for building JSON fragment for infrastructure list array
#
# The infrastructure list is a list of (name,type) pairs, of which either may be
# null but not both
###############################################################################
function releaseEventListToString() {
    eval "declare -A list="${1#*=}

    echo -n $(listToString "$(declare -p list)" "release_event_id" "release_event_type_cd")
}

###############################################################################
# This converts a 2D string array into a key:k value:v JSON formatted array of pairs
#  listToString "$(declare -p assoc_array)" "KKkey" "VVvalue"
###############################################################################
function listToString() {
    eval "declare -A list="${1#*=}
    local keyName=$2
    local valueName=$3

    local entries=${#list[@]}
    local len=$(echo "($entries / 2)" | bc)

    local text=" [\n"
    for (( i = 0 ; i < $len ; i++ )); do
        if [[ $i != 0 ]]; then 
            text+=",\n"
        fi
        text+="\t{";
        text+="\"$keyName\": ";
        local keyValue=""
        if [[ ${#list[$i,0]} != 0 ]]; then
            keyValue="${list[$i,0]}" 
        fi
        local valueValue=""
        if [[ ${#list[$i,1]} != 0 ]]; then
            valueValue="${list[$i,1]}" 
        fi
        text+="\"$keyValue\""
        text+=",";
        text+="\"$valueName\": ";
        text+="\"$valueValue\""
        text+="}";
    done
    text+="\n]"

    echo -n $text
}

###############################################################################
# internal utility method for building JSON fragment for custom attribute list array
#
# The custom atttribute list is a list of (name,type) pairs, of which either may be
# null but not both
#  customAttributeListToString "\t" "$(declare -p assoc_array)"
###############################################################################
function customAttributeListToString() {
    local indent="$1"
    shift
    eval "declare -A list="${1#*=}
    echo $(keyValueListToString "$indent" "$(declare -p list)")
}

###############################################################################
# internal utility method for building JSON fragment for protocol options list array
#
# The protocol options list is a list of (name,type) pairs, of which either may be
# null but not both
#  protocolOptionListToString "\t" "$(declare -p assoc_array)"
###############################################################################
function protocolOptionListToString() {
    local indent="$1"
    shift
    eval "declare -A list="${1#*=}
    echo $(keyValueListToString "$indent" "$(declare -p list)")
}

###############################################################################
# internal utility method for building JSON fragment for infrastructure list array
#
# The infrastructure list is a list of (name,type) pairs, of which either may be
# null but not both
#  envVarListToString "\t" "$(declare -p assoc_array)"
###############################################################################
function envVarListToString() {
    local indent="$1"
    shift
    eval "declare -A list="${1#*=}
    echo $(keyValueListToString "$indent" "$(declare -p list)")
}

###############################################################################
# generic form of building a JSON string from a list of key value pairs
# must be called like this
#  keyValueListToString "\t" "$(declare -p assoc_array)"
###############################################################################
function keyValueListToString() {
    local indent="$1"
    shift
    eval "declare -A list="${1#*=}

    local entries=${#list[@]}
    local len=$(echo "($entries / 2)" | bc)

#    echo "LIST '${list[@]}'" 1>&2
#    echo "LEN  '$len'"       1>&2

    if [[ $len == 0 ]]; then
        echo -n ""
        return
    fi

    local text=" {\n"
    for (( i = 0 ; i < $len ; i++ )) ; do
        if [[ $i != 0 ]]; then
            text+=",\n"
        fi
        text+="$indent\"${list[$i,0]}\""
        text+=": "
        text+="\"${list[$i,1]}\""
    done
    
    if [[ ${#indent} > 0 ]]; then
        # chop off 2 char from indentation if using TABs 1 indent level
        # the chop is of 2 because tab character is represented as \t
        indent=${indent:2}
    fi
    text+="\n$indent}"
    echo $text
}	

###############################################################################
#### This will be similar to code to send to REST endpoint for kafka
###############################################################################
#### local rabbitmqhost=10.16.0.81
#### local rabbitmqhost=https://cqmweb.na.sas.com    # not using secure protocol
###############################################################################
###function internalSendToCQM() {
###    if [[ $# != 1 ]]; then
###       echo "ERROR: ${FUNCNAME[0]} requires 1 argument (message) json formatted"
###       echo "ERROR: Current arguments $#: ${FUNCNAME[0]} $@"
###       echo ERROR: line: $(caller)
###       exit 1
###    fi
###
###    local payload="$1"
###    #---------------------------------------------
###    # This escapes all the double quotes in the JSON
###    # to make it a normal string
###    #---------------------------------------------
###    payload=$(echo $payload | sed -e 's/"/\\"/g')
###
###    local vhost=%2F
###    local exchange=
###    local queue=$(getQueue)
###
###    local rabbitmqhost=http://cqm.na.sas.com
###    local rabbituser=sasclient
###    local rabbitpass=sasclientpw
###
###    local body="{ \"payload\": \"${payload}\", \"properties\":{}, \"payload_encoding\":\"string\", \"routing_key\":\"${queue}\" }"
###
###    if (( $cqm_debug != 0 )); then
###        echo "curl -k -s -u ${rabbituser}:${rabbitpass} -H 'Content-Type: application/json' \
###                -XPOST ${rabbitmqhost}:15672/api/exchanges/${vhost}/${exchange}/publish -d ${body}"
###    fi
###
###    local response=$(curl -k -s -u ${rabbituser}:${rabbitpass} -H 'Content-Type: application/json' \
###          -XPOST ${rabbitmqhost}:15672/api/exchanges/${vhost}/${exchange}/publish \
###          -d "${body}")
###
###    returncode=$!
###
###    if (( $cqm_debug != 0 )); then
###        echo "DEBUG: rabbit body       = ${body}"
###        echo "DEBUG: rabbit returncode = ${returncode}"
###        echo "DEBUG: rabbit response   = ${response}"
###    fi
###
###    # this is the response we expect, for anything else print
###    if [ "$response" != "{\"routed\":true}" ]; then
###        echo "ERROR: rabbit body       = ${body}"
###        echo "ERROR: rabbit returncode = ${returncode}"
###        echo "ERROR: rabbit response   = '${response}'    --- not expected"
###    else 
###        echo "INFO: send OK"
###    fi
###
###}
