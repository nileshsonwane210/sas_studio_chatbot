This README describes how to use the general CQM parser translator. This
parsers job is to read a variety of inputs and translate and extract
data and write it out as CQM TSV input file.

The help text is as follows

```
usage: GeneralParser.py [-h] [-debug] [-verbose] [-jmeter] [-rick]
                        [-hasHeader] [-ut USERTHREADID] -in INFILE -out
                        OUTFILE [-tms TESTMETRICSTART] [-tl TESTLEVEL]
                        [-tc TESTCLASS] [-ec ERRORCOLUMN] [-tm name col]
                        [-cm name col]

options:
  -h, --help            show this help message and exit
  -debug, -d, --debug   Enable debug output
  -verbose, -v, --verbose
                        Enable verbose output
  -jmeter, -j, --jmeter
                        parsing jmeter csv as input file

<<<<<<< this name is temporary until file type is identified >>>>>>>
  -rick, -r, --rick     parsing rick's csv as input file


  -hasHeader, -has, -hdr
                        Indicates that the raw input file contains a header
                        row
  -ut USERTHREADID, -user USERTHREADID, -thread USERTHREADID
                        Indicates id associated with the user or thread
  -in INFILE, -input INFILE
                        Log or CSV File containing input data to parse
  -out OUTFILE, -output OUTFILE
                        Output CQM TSV Parser input .tsv file format
  -tms TESTMETRICSTART, -testMetricStart TESTMETRICSTART
                        Column containing the test metric start time in the
                        raw input
  -tl TESTLEVEL, -testlevel TESTLEVEL
                        Column containing the values to be used to construct
                        the test level. semicolon separated list of column
                        numbers and $file or $dir
  -tc TESTCLASS, -testclass TESTCLASS
                        Column or @value containing the string to be used in
                        the testClass field
  -ec ERRORCOLUMN, -errorColumn ERRORCOLUMN
                        Column containing the string to be used in the error
                        text field
  -tm name col, -testMetric name col
                        Argument defining Metric Name and column in raw input
  -cm name col, -customMetric name col
                        Argument defining Custom Metric Name and column in raw
                        input
```
                        

All variations of the command expect to be told the input and output files
and optionally -debug and -verbose
```
    -in  input-file
    -out output-file
    [-verbose]
    [-debug]
```

For example to process a JMeter CSV output file the command line would be
```
    -hasHeader
    -testLevel                         "$bdir3;$bdir2;$bdir;$bfile;2"
    -testMetricStart                   0
    -userThreadId                      12
    -testClass                         5
    -testMetric   "Elapsed Time"       1 
    -testMetric   "Status"             4 
    -testMetric   "Passed Flag"        7
    -testMetric   "URL"               13
    -customMetric "Latency"           14
    -customMetric "IdleTime"          15
    -customMetric "Connect"           16
    -customMetric "bytes"              9
    -customMetric "sentBytes"         10
    -customMetric "ResponseMessage"    4
    -errorColumn                       8
```

Alternatively, since JMeter is a known format -jmeter will provide all the above
```
    -jmeter
```

To process Rick's input file (file type name TBD) the command line is
```
    -hasHeader
    -testLevel                                          "0;1"
    -testMetricStart                                    0
    -testClass                                          2
    -testMetric "Elapsed Time"                          3
    -customMetric "Avg Memory (kB)"                     4
    -customMetric "Avg Page Reclaims"                   5
    -customMetric "Avg Voluntary Context Switches"      6
    -customMetric "Avg Involuntary Context Switches"    7
```

Alternatively, since <TDB> is a known format -rick (temporary) will provide all the above
```
    -rick
```

As seen above there are a few special variable that may be used with testLevel. These
include:
    $file       - path to input file name without file extension
    $bfile      - basename of $file, basically simple file name no extension
    $dir        - the full directory path to input file
    $bdir       - basename of $file, basically just the parent directory name
    $bdir2      - basename(dirname) of file, the grandparent directory name
    $bdir3      - basename(dirname(dirname)) of file, the great grandparent dir name

These are often used when constructing the test level path when the path contains
metadata that would be useful in tracking the data. These are ONLY used in the
test level field.

When using the -testMetric option the name that follows MUST be a predefined 
CQM metric name. However the -customMetric option allows you to define any name
associated with your data, but at least one real metric name must be specified.

Not all field are required but at a minimum the following are expected.
```
    -testLevel                                          "0;1"
    -testMetricStart                                    0
    -testMetric "Elapsed Time"                          3
```
