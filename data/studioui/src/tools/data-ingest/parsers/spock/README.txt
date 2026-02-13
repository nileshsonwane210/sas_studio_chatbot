This README describes how to use the spockParse.py program

The program assumes that you have cloned the git repository 

git clone git@gitlab.sas.com:quest/RPE/cqm/data-ingest.git {yourDir}

You should copy the file spock.py.properties from git 
to your runtime directory and make the appropriate changes to reflect 
your test run. 

If you XML file output does not include the timestamp field in the testsuite 
line, you will need to set the test_run_timestamp field in the properties file to 
supply an test run timestamp.

The spock.py.properties file is pretty self explanitory and 
any questions concerning values will need to be answered by querying the CQM database
tables corresponding to the fields in question. Many of the questions 
can be answered from the information available on the CQM Confluence
page.

https://rndconfluence.sas.com/confluence/pages/viewpage.action?pageId=77169559

Another useful resource for figuring out what values to put in which properties
is with the http://cqmweb.na.sas.com. This website tool lets you enter values into
the various fields, but also support searching the DB for matching values based upon
partial search information.

The command line options are as follows

PYTHON

$ python3 spockParse.py --help
usage: spockParser.py [-h] [-d] [-v] [-nogo] [-show] [-noprop] [-conf CONFIGDIR] [-p PROPFILE] -dir DIRECTORY -t TEST_NM [-replace PROP_KEY PROP_VALUE]
                      [-set PROP_KEY PROP_VALUE] [-clear CLEAR_LIST] [-append [APPEND_LIST [APPEND_LIST ...]]]

optional arguments:
  -h, --help            show this help message and exit
  -d, --debug           Enable debug output
  -v, --verbose         Enable verbose output
  -nogo, -noGo, --nogo  Excute but do not post to CQM
  -show                 Print the resulting JSON
  -noprop               Indicates that no property files is being used. All values set via cmd-line.
  -conf CONFIGDIR, -config CONFIGDIR, -configdir CONFIGDIR
                        Name of config directory
  -p PROPFILE, -prop PROPFILE, -propFile PROPFILE, -properties PROPFILE
                        Path to properties file
  -dir DIRECTORY, -in DIRECTORY, -indir DIRECTORY, -input DIRECTORY
                        Directory containing spock output files
  -t TEST_NM, -test TEST_NM, -testName TEST_NM, -testname TEST_NM
                        Specify the test name
  -replace PROP_KEY PROP_VALUE, --replace_arg PROP_KEY PROP_VALUE
                        Same as '-set', Replaces an argument with the given 'k v' values. Example: --replace_arg test_desc "New Test Description" --replace_arg
                        test_type_cd "Ranorex" Can be used multiple times.
  -set PROP_KEY PROP_VALUE, --set PROP_KEY PROP_VALUE, --set_arg PROP_KEY PROP_VALUE
                        Sets and overrides property file values with the given 'k v' values. Example: -set test_desc "New Test Description" -set test_type_cd "Ranorex"
                        Can be used multiple times.
  -clear CLEAR_LIST, --clear_list CLEAR_LIST
                        Clears a list of any values in the properties file
  -append [APPEND_LIST [APPEND_LIST ...]], --append_list [APPEND_LIST [APPEND_LIST ...]]
                        Appends values to a list in the properties file. 2 or 3 values are accepted. Example: --append_list env_var_list env_var --append_list
                        custom_test_run_attribute_list attr_name3 attr_val4 The above would add env_var to the env_var_list, and attr_name3:attr_val4 to the
                        custom_test_run_attribute_list



Typical output looks something like this.

$ python ./spockParser/spockParse.py -test spock3 -p spockParser/spock.py.properties -indir spockParser/samples

        spockParser/spock.properties
Beginning
        spockParser/samples/TEST-com.sas.dataflow.representations.flows.ActionStatusSpec.xml
        spockParser/samples/TEST-com.sas.dataflow.representations.flows.CtmRequestEnvelopeSpec.xml
        spockParser/samples/TEST-com.sas.dataflow.representations.flows.DataFlowJobSpec.xml
        spockParser/samples/TEST-com.sas.dataflow.representations.flows.DataFlowSpec.xml
        spockParser/samples/TEST-com.sas.dataflow.representations.flows.NodeSpec.xml
        spockParser/samples/TEST-com.sas.dataflow.representations.flows.OutputPortAndTableSpec.xml
        spockParser/samples/TEST-com.sas.dataflow.representations.flows.OutputPortReferenceSpec.xml
        spockParser/samples/TEST-com.sas.dataflow.representations.flows.ReferenceSpec.xml
        spockParser/samples/TEST-com.sas.dataflow.representations.flows.TableStructureParameterSpec.xml
        spockParser/samples/TEST-com.sas.dataflow.representations.flows.TaskSpec.xml
        spockParser/samples/TEST-com.sas.dataflow.representations.flows.TaskSummarySpec.xml
        spockParser/samples/TEST-com.sas.dataflow.representations.steps.StepSpec.xml
        spockParser/samples/TEST-com.sas.dataflow.representations.util.TableStructureParameterColumnsDeserializerSpec.xml
OUT: OK cqm.test 0 1726257 5bcf4ddc-c103-47a1-b0a9-93f8f95f9d73 http_code=200

Questions can be forwarded to
Scott.Waldon@sas.com
