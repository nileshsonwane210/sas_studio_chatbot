#!/bin/perl
############################################################################
# This is the CQM parser for spock output files. Those files are in the XUnit
# format and contain only measurement data. The DU under test data is not
# contained within and must be supplied to this program via a config file.
# All the properties understood by CQM are defined in that file.
# When running this program the user must supply a 'testname' for the 
# execution of the test. For the same testcontainer that name should be the
# same for all runs. Internally the CQM Helper will provide a unique name
# for each test_run of that test.
############################################################################

use strict;
use warnings;

use File::Basename qw(dirname basename);
use Cwd qw(abs_path);

# if perl code is in 'bin' subdir and 'lib' is sister to bin do this.
#use lib dirname(dirname abs_path $0) . '/lib';## add (pwd $0) ../lib to perl library path
# if perl code is in directory immediately beneath where binary is - use this.
#use lib (dirname abs_path $0) . '/lib';## add (pwd $0) ./lib to perl library path

use lib (dirname abs_path $0); ## add (pwd $0) . to perl library path
use lib (dirname abs_path $0) . '/../../helpers/perl'; ## add (pwd $0) ../exampleTestMetrics_perl to perl library path

CQMHelper::setRegExNormalizationDir((dirname abs_path $0)."/../../helpers/shared");
CQMHelper::setAugmentHelper("spock");

############################################################################
# Code begins here. These two MAPS are only used for key validation and to
# detect any unexpected keys in the input data.
############################################################################
use CQMHelper;

# grep testsuite *.xml | sed -e 's/ /\n/g'  | sed -e 's/>$//' | grep -v testsuite | awk -F= '{print $1}' | sort -u

our %TEST_SUITE_KEYS = (
    "errors"    => 0,
    "failures"  => 1,
    "hostname"  => 2,
    "name"      => 3,
    "skipped"   => 4,
    "tests"     => 5,
    "time"      => 6,
    "timestamp" => 7,
    "package"   => 8,   # only seen in Barbara Deaton's spock files
    "id"        => 9,   # only seen in Barbara Deaton's spock files
);

# grep testcase *.xml | sed -e 's/^.*<testcase //' | sed -e 's/" /"\n/g' | awk -F= '{ print $1 }' | sort -u
our %TEST_CASE_KEYS = (
    "classname" => 0,
    "name"      => 1,
    "time"      => 2,
    "priority"  => 3,       # this is via Paul Smiley's Java Annotation mechanism, if present
);

our $nextSuite = 0; 
our $debug = 0;
our $verbose = 0;
our $noGo = 0;
our $lastTimestamp = undef;

############################################################################
# This function returns the list of files in the given input directory that
# have the .xml extension.
############################################################################
sub getFiles {
    my ($dir) = @_;
    return glob("$dir/*.xml");
}

############################################################################
# The grep command below will extract from the XML input the keyword terms
# found in the testsuite input line.
#
# grep testsuite *.xml | sed -e 's/ /\n/g'  | sed -e 's/>$//' | grep -v testsuite | awk -F= '{print $1}' | sort -u
#
# This function performs a similar function, except that it captures not only
# the keys but the values as well and saves the data into a hashmap that is
# returned. This function is called for every line of input containing the
# term '<testsuite'.
#
# undef is returned for any line that is mistakenly called
############################################################################
sub processTestSuite {
    my ($propMap, $line) = @_;

    # return undef when encountering the end of testsuite line
    return undef if $line =~ m#</testsuite>#;

    $line =~ s/^\s*//g;         # trim leading
    $line =~ s/\s*$//g;         # trim trailing
    $line =~ s#<testsuite ##;   # remove begin xml block marker
    $line =~ s#</testsuite>##;  # remove end xml block marker if multi-line
    # order matters on these two
    $line =~ s#/>$##;           # chop off XML end block '/>'
    $line =~ s#>$##;            # remove end xml block marker if single-line '>'

    $line =~ s/'/"/g;       # replace (") with (') so that later logic can use " only
    $line =~ s/" /"\n/g;    # replace (" ) with ("\n) so that we can split on newline later

    my @parts = split(m/\n/,$line);

    my %map = ();
    foreach my $part ( @parts ) {

        print "\t\t$part\n" if $debug;

        my ( $key, $value ) = split(m/=/,$part);
        $key =~ s/^\s*//g;    # trim leading
        $key =~ s/\s*$//g;    # trim trailing

        $value =~ s/^\s*//g;    # trim leading
        $value =~ s/\s*$//g;    # trim trailing

        $key =~ s/^"//g;    # trim leading "
        $key =~ s/"$//g;    # trim trailing "

        $value =~ s/^"//g;    # trim leading "
        $value =~ s/"$//g;    # trim trailing "

        $map{$key} = $value;

        print "\t\t'$key'\t\t=>\t\t'$value'\n" if $debug;
    }

    $map{name}      = 'testSuite-'.(++$nextSuite)    if ! defined $map{name};
    $map{timestamp} = $propMap->{test_run_timestamp} if ! defined $map{timestamp};

    die "Neither the testsuite record nor the properties file defined the 'timestamp' attribute (or prop 'test_run_timestamp' (default))\n" if ! defined $map{timestamp};

    return \%map;
}

############################################################################
# The grep command below will extract from the XML input the keyword terms
# found in the testcase input line.
#
# grep testcase *.xml | sed -e 's/^.*<testcase //' | sed -e 's/" /"\n/g' | awk -F= '{ print $1 }' | sort -u
#
# This function performs a similar function, except that it captures not only
# the keys but the values as well and saves the data into a hashmap that is
# returned. This function is called for every line of input containing the
# term '<testcase'.
#
# undef is returned for any line that is mistakenly called
############################################################################
sub processTestCase {
    my ($propMap, $line) = @_;

    # return undef when encountering the end of testsuite line
    return undef if $line =~ m#</testcase>#;

#    print "ENTER: processTestCase($line);\n";

    $line =~ s/^\s*//g;         # trim leading
    $line =~ s/\s*$//g;         # trim trailing

    $line =~ s#<testcase ##;    # remove begin xml block marker
    $line =~ s#</testcase>##;   # remove end xml block marker if multi-line
    # order matters on these two
    $line =~ s#/>$##;           # chop off XML end block '/>'
    $line =~ s#>$##;            # remove end xml block marker if single-line '>'

    $line =~ s/'/"/g;       # replace (") with (') so that later logic can use " only
    $line =~ s/" /"\n/g;    # replace (" ) with ("\n) so that we can split on newline later

    my @parts = split(m/\n/,$line);

    my %map = ();
    foreach my $part ( @parts ) {

        print "\t\t$part\n" if $debug;

        my ( $key, $value ) = split(m/=/,$part);
        $key =~ s/^\s*//g;    # trim leading
        $key =~ s/\s*$//g;    # trim trailing

        $value =~ s/^\s*//g;    # trim leading
        $value =~ s/\s*$//g;    # trim trailing

        $key =~ s/^"//g;    # trim leading "
        $key =~ s/"$//g;    # trim trailing "

        $value =~ s/^"//g;    # trim leading "
        $value =~ s/"$//g;    # trim trailing "

        $map{$key} = $value;

        print "\t\t'$key'\t\t=>\t\t'$value'\n" if $debug;
    }

    return \%map;
}

############################################################################
#
############################################################################
sub scanFilesForFirstTimestamp {
    my ($propMap,@files) = @_;

    my $startTime = undef;
    foreach my $file ( @files ) {
#        print "\t$file\n";
        open(F,"<$file") || die "Can't open file $file $!\n";
        my @slurp = <F>;
        close(F);

        foreach my $line ( @slurp ) {
            $line =~ s/^\s*//g; # trim leading
            $line =~ s/\s*$//g; # trim trailing
            next if $line eq "";

            if ( $line =~ m/<testsuites/ || $line =~ m/<\/testsuites>/ ) {
                # ignore the plural form
                next;
            }
            elsif ( $line =~ m/<testsuite/ ) {
                my $map = processTestSuite($propMap,$line);
                if ( defined $map ) {
                    if ( defined $map->{timestamp} ) {
                        my $sTime = $map->{timestamp};

#print "TS: $sTime\n"; 
                        if ( ! defined $startTime ) {
                            $startTime = $sTime;
                        }
                        else {
                            if ( $sTime le $startTime ) {
                                $startTime = $sTime;
                            }
                        }
                    }
                }
            }
        }
    }

    # this method is only called if the property is not set, so if
    # we find a value, go ahead and reset the property with lowest time found
    if ( defined $startTime ) {
#print "Reset TS: $startTime\n"; 
        $propMap->{"test_run_start_dttm"} = $startTime;
    }
}

############################################################################
# This is the main driver function. It is given the CQM properties map and 
# a list of files to process. It iterates over the list of files, reads each
# one and processes them line by line, calling processTestSuite or processTestCase
# accordingly. After each of those calls it then calls recordSuite or recordCase
# to convert the data in the CQM recordMetric calls. Lastly it publishes
# JSON structure built by the CQM API calls to the kafka topic for processing. 
############################################################################
sub process {
    my ($propMap, @files) = @_;
    my $suiteMap = undef;
    my $caseMap = undef;

    # no need to double process file processing if this value is already set
    if ( ! defined $propMap->{"test_run_start_dttm"} ) {
        scanFilesForFirstTimestamp($propMap,@files);
    }

    my $cqm = startRecording($propMap);
    foreach my $file ( @files ) {
        
        print "\t$file\n" if $verbose;

        open(F,"<$file") || die "Can't open file $file $!\n";
        my @slurp = <F>;
        close(F);

        foreach my $line ( @slurp ) {
            $line =~ s/^\s*//g; # trim leading
            $line =~ s/\s*$//g; # trim trailing
            next if $line eq "";

            if ( $line =~ m/<testsuites/ || $line =~ m/<\/testsuites>/ ) {
                # ignore the plural form
                next;
            }
            elsif ( $line =~ m/<testsuite/ ) {
                my $map = processTestSuite($propMap,$line);
                if ( defined $map ) {
                    $suiteMap = $map;
                    recordSuite($cqm,$propMap,$suiteMap);
                }
            }
            elsif ( $line =~ m/<testcase/ ) {
#                print "CALL: processTestCase($line);\n";
                $caseMap = processTestCase($propMap,$line);
                if ( defined $caseMap ) {
                    recordCase($cqm,$propMap,$suiteMap,$caseMap);
                }
            }
        }
    }
    
    # the end time is most likely the same as the start time
    if ( defined $lastTimestamp ) {
        $cqm->setTestEndTime($lastTimestamp);
    }

    # publish on exit
    CQMHelper::setPublish();
    $cqm->closeJSon();
}

############################################################################
# This function simply reads a file, ignoring comment lines and blank lines
# and extracting key=value information and building a hashMap from that and
# returning it. Care is taken to ensure the strings are trimmed and have no
# leading and trailing spaces (or newlines) and no extra double quotes.
############################################################################
sub readProperties {
    my ($propFile) = @_;

    print "\t$propFile\n" if $verbose;

    open(F,"<$propFile") || die "Can't open file $propFile $!\n";
    my @slurp = <F>;
    close(F);

    my %map = ();
    foreach my $line ( @slurp ) {
        $line =~ s/^\s*//g; # trim leading
        $line =~ s/\s*$//g; # trim trailing
        next if $line eq "";    # skip blank lines
        next if $line =~ m/^#/; # skip if starts with comment

        print "\t\t$line\n" if $debug;

        my ( $key, $value ) = split(m/=/,$line);
        $key = trim($key);
        $value = trim($value);

        $key =~ s/^"//g;    # trim leading "
        $key =~ s/"$//g;    # trim trailing "

        $value =~ s/^"//g;    # trim leading "
        $value =~ s/"$//g;    # trim trailing "

        $map{$key} = $value;

        print "\t\t$key\t\t=>\t\t$value\n" if $debug;
    
    }
    return \%map;
}

############################################################################
# There are certain CQM properties that are absolutely required. During the
# CQM initialization, when these are being set, the setter methods use this
# function to cause the program to terminate if a required field is missing.
############################################################################
sub dieIfNotSet {
    my ( $name, $map ) = @_;
    my $value = $map->{$name};

    $value = trim($value);

    if ( !defined $value || length($value) == 0 ) {
        die "'$name' was not defined in properties file\nMapKeys\n\t'" . join("'\n\t'",(sort keys %{$map}))."'\n";
    }
    return $value;
}

############################################################################
# This function is used to retrieve a CQM property from a map and if not 
# set provide a default. This is used for the boolean properties where a
# value of 0 or 1 is expected and it cannot be left blank.
############################################################################
sub defaultIfNotSet {
    my ( $name, $map, $default ) = @_;
    my $value = $map->{$name};

    $value = trim($value);

    if ( !defined $value || length($value) == 0 ) {
        $value = $default;
    }
    return $value;
}

############################################################################
# This function is a wrapper around the map get access pattern. 
# This method encapsulates the logic that if (the key is not found returns 
# undef, or if (the value of the key is empty string it also returns undef.
# This greatly simplifies the access code, eliminating
# needless repetition of this pattern
############################################################################
sub getAllowUndef {
    my ($name,$map) = @_;

    my $value = $map->{$name};

    if ( defined $value ) {
        $value = trim($value);
        if (length($value) == 0 ) {
            $value = undef;
        }
    }

    return $value;
}

############################################################################
# Trims leading and trailing spaces and if undefined returns empty string
############################################################################
sub trim {
    my ($str) = @_;
    return "" if ! defined $str;

    $str =~ s/^\s*//g;  #strip leading whitespace
    $str =~ s/\s*$//g;  #strip trailing whitespace

    return $str;
}

############################################################################
# This function is used to process CQM's special list formats. These are 
# somewhat tricky and are stored in PERL's unique form for initializing an
# array of arrays. This evals the expression to let PERL do the work of 
# constructing the objects from the string form.
############################################################################
sub evalList {
    my ( $value ) = @_;
    if ( defined $value ) {
        $value = trim($value);
        if (length($value) == 0 ) {
            $value = undef;
        }

        # if still defined
        if ( defined $value ) {
            # if PERL gets a PYTHON PROPERTY FILE or list with [] it will convert them to PERL ()'s
            if ( $value =~ m/^\[/ ) {
                substr($value,0,1) = "(";
                my $len = length($value);
                substr($value,$len-1,1) = ")";
            }

            return eval $value;
        }
    }
    return ();
}

############################################################################
# This function is called to initialize CQM and perform all its setup tasks
# if this function does not exit, when finished CQM is ready to accept
# metrics for recording.
############################################################################
sub startRecording {
    my ($propMap) = @_;

    # required
    my $testName             = dieIfNotSet("test_nm",$propMap);
    my $email                = dieIfNotSet("support_email_id",$propMap);
    my $departmentName       = dieIfNotSet("department_nm",$propMap);

    # optional
    my $topic                = getAllowUndef("topic",$propMap);
    my $broker               = $propMap->{"broker"};

    my $userId               = $propMap->{"user_id"};
    my $typeCode             = $propMap->{"test_type_cd"};
    my $description          = $propMap->{"test_desc"};
    my $urlResult            = $propMap->{"test_result_url_txt"};
    my $resultCode           = $propMap->{"test_result_cd"};
    my $containerName        = $propMap->{"container_nm"};
    my $containerId          = $propMap->{"container_id"};
    my $productName          = $propMap->{"tested_product_nm"};
    my $productVersionNumber = $propMap->{"tested_product_version_no"};
    my $productTypeCode      = $propMap->{"tested_product_type_cd"};
    my $productPlatformCode  = $propMap->{"product_platform_cd"};
    my $productPackageCode   = $propMap->{"product_package_cd"};
    my $promotionStageCode   = $propMap->{"promotion_stage_cd"};

    # list of env var names, or '*' or empty for none
    my @envVarList           = evalList($propMap->{"env_var_list"});

    my @projectList          = evalList($propMap->{"project_list"});
    my @releaseEventList     = evalList($propMap->{"release_event_list"});
    my @infrastructureList   = evalList($propMap->{"infrastructure_list"});
    my @customAttributeList  = evalList($propMap->{"custom_test_run_attribute_list"});

    # optional with defaults
    my $trace                = defaultIfNotSet("trace",$propMap,0);
    my $verbose              = defaultIfNotSet("verbose",$propMap,0);
    my $streaming            = defaultIfNotSet("streaming",$propMap,0);
    my $normalize            = defaultIfNotSet("normalize",$propMap,1);

    my $testRunName   = $testName . "-" . CQMHelper::getTestRunUniqueTimestamp();

    # default to current time unless passed via cmdline or in property file
    my $testStartTime = CQMHelper::getCurrentFormattedTimestamp();					# returns String
    if ( defined $propMap->{"test_run_start_dttm"} ) {
        $testStartTime = $propMap->{"test_run_start_dttm"};
    }
    # users want time to default to first record in xml file not current time.

    $propMap->{'test_run_nm'} = $testRunName;

    my $cqm = CQMHelper::->new();
    
    print "Beginning\n" if $debug;
    if ( $noGo ) {
        $cqm->setTopic(undef);
    }
    else {
        $cqm->setTopic($topic);
    }
    $cqm->setStreaming($streaming);

    # these are the 6 required fields that must be set before initialize is called
    $cqm->setEmail($email);
    $cqm->setDeptName($departmentName);
    $cqm->setUserId($userId);

    $cqm->setTestName($testName);
    $cqm->setRunName($testRunName);
    $cqm->setTestStartTime($testStartTime);				# accepts java.util.Date or String in correct format

    # the following fields are optional and may be called after initialize and before any metric collection calls
    $cqm->setNormalizeErrors($normalize); 
    $cqm->setTrace($trace); 
    $cqm->setVerbose($verbose); 
    
    $cqm->setTypeCode($typeCode);
    $cqm->setDescription($description);
    $cqm->setResultURL($urlResult);
    $cqm->setResultCode($resultCode);
    $cqm->setContainerName($containerName);
    $cqm->setContainerId($containerId);
    $cqm->setProductPlatformCode($productPlatformCode);
    $cqm->setProductPackageCode($productPackageCode);
    $cqm->setPromotionStage($promotionStageCode);

    $cqm->setTestedProduct($productName,$productVersionNumber,$productTypeCode);

    # lists
    $cqm->setProjectList(@projectList);
    $cqm->setReleaseEventList(@releaseEventList);
    $cqm->setInfrastructureList(@infrastructureList);
    $cqm->setCustomAttributeList(@customAttributeList);

    # cqm->initialize will throw if any settings are missing - no set calls other than metrics after this point

    # the env section initialization logic will ignore any env with null
    if ( scalar(@envVarList) == 0 ) {
        # NONE
        $cqm->initialize(undef);
    }
    else {
        if ( scalar(@envVarList) == 1 && $envVarList[0] eq "*") {
            # get full env from system env var
            $cqm->initialize();
        }
        else {
            my @envList = ();
            foreach my $name ( @envVarList ) {
                my $value = $ENV{$name};
                if ( ! defined $value || length($value) == 0 ) {
                    $value = "undefined";
                }

                my @list = ();
                push(@list,$name);
                push(@list,$value);
                push(@envList,\@list);
            }

            $cqm->initialize(@envList);
        }
    }

    print "Initialization Complete\n" if $debug;
    return $cqm;
}

############################################################################
# This method is given a value and attempts to convert it to seconds, depending
# upon the input format. SAS reports elapsed times in either
# sec.msec              1.23
# min:sec.msec        1:1.23
# hr:min:sec        1:1:1
# hr:min:sec.msec   1:1:1.23
# probably others with days, but have not observed
# this converts all of these to seconds for easier time based comparisons
############################################################################
sub extractAsNumber {
    my ($value) = @_;

    my $seconds = $value;
    #                 HH  :  MM  :  SS   . SS
    if ( $value =~ m/(\d+):(\d\d):(\d\d)\.(\d\d)/ ) {
        my $hr = $1;
        my $min = $2;
        my $sec = $3;
        my $frac = $4;
        $seconds = $hr * 3600 + $min * 60 + $sec + $frac/100.0;
    }
    #                    HH  :  MM  :  SS
    elsif ( $value =~ m/(\d+):(\d\d):(\d\d)/ ) {
        my $hr = $1;
        my $min = $2;
        my $sec = $3;
        $seconds = $hr * 3600 + $min * 60 + $sec;
    }
    #                    MM  :  SS   . SS
    elsif ( $value =~ m/(\d+):(\d\d)\.(\d\d)/ ) {
        my $min = $1;
        my $sec = $2;
        my $frac = $3;
        $seconds = $min * 60 + $sec + $frac/100.0;
    }
    #                    MM  :  SS   
    elsif ( $value =~ m/(\d+):(\d+)/ ) {
        my $min = $1;
        my $sec = $2;

        $seconds = $min * 60 + $sec;
    }

#print "Save $value as $seconds\n";
    return $seconds;
}

############################################################################
# This function processes the data previously extracted from a testsuite
# record and to convert it to CQM recordMetric calls. The various fields 
# are taken from the map and converted to the appropriate metric type.
#
# Suites define the following fields
#
#    "errors"    => 0,
#    "failures"  => 1,
#    "hostname"  => 2,
#    "name"      => 3,
#    "skipped"   => 4,
#    "tests"     => 5,
#    "time"      => 6,
#    "timestamp" => 7,
############################################################################
sub recordSuite {
    my ($cqm,$propMap,$suiteMap) = @_;

    my $testName    = $propMap->{"test_nm"};
    my $testRunName = $propMap->{"test_run_nm"};
    my $suiteName   = $suiteMap->{"name"};
    my $timestamp   = $suiteMap->{"timestamp"};

    # the last timestamp observed is used for recording end test time
    # if not supplied externally by the user
    if ( ! defined $propMap->{test_run_end_dttm} ) {
        $lastTimestamp  = $timestamp;
    }

    # each of these is a metric
    my $errors      = $suiteMap->{"errors"};
    my $failures    = $suiteMap->{"failures"};
    my $skipped     = $suiteMap->{"skipped"};
    my $tests       = $suiteMap->{"tests"};
    my $time        = $suiteMap->{"time"};

    if ( $time =~ m/:/ ) {
        $time = extractAsNumber($time); 
    }

    # if any of these terms are missing set them to zero
    $errors = 0     if ! defined $errors;
    $failures = 0   if ! defined $failures;
    $skipped = 0    if ! defined $skipped;
    $tests = 0      if ! defined $tests;
    $time = 0       if ! defined $time;

    # some spock files contain this data - don't know if I should do anything with it yet
    my $id          = defined $suiteMap->{"id"}     ? $suiteMap->{"id"}      : undef;
    my $pkg         = defined $suiteMap->{"package"}? $suiteMap->{"package"} : undef;

    my $iteration   = 1;

    my $suiteClass   = $suiteName;

    print "KEYS\n\t".join("\n\t",(sort keys %{$suiteMap}))."\n" if $debug;

    foreach my $key ( sort keys %{$suiteMap} ) {
        # each of these is expected and recognized
        # we want notification if something else appears
        if ( $key eq "errors" ) {
        }
        elsif ( $key eq "failures" ) {
        }
        elsif ( $key eq "hostname" ) {
        }
        elsif ( $key eq "skipped" ) {
        }
        elsif ( $key eq "tests" ) {
        }
        elsif ( $key eq "time" ) {
        }
        elsif ( $key eq "name" ) {
        }
        elsif ( $key eq "timestamp" ) {
        }
        elsif ( $key eq "package" ) {
        }
        elsif ( $key eq "id" ) {
        }
        else {
            warn "Unrecoginized testSuite key '$key'\n";
        }
    }

    # specialized math
    my $successes = $tests - $failures - $skipped - $errors;

    print "cqm->recordMetric('$testName---$suiteName', '$suiteClass', $iteration, $timestamp, $timestamp, 'Total Errors', $errors);\n" if $verbose;
    print "cqm->recordMetric('$testName---$suiteName', '$suiteClass', $iteration, $timestamp, $timestamp, 'Total Failures', $failures);\n" if $verbose;
    print "cqm->recordMetric('$testName---$suiteName', '$suiteClass', $iteration, $timestamp, $timestamp, 'Total Tests Skipped', $skipped);\n" if $verbose;
    print "cqm->recordMetric('$testName---$suiteName', '$suiteClass', $iteration, $timestamp, $timestamp, 'Total Tests', $tests);\n" if $verbose;
    print "cqm->recordMetric('$testName---$suiteName', '$suiteClass', $iteration, $timestamp, $timestamp, 'Total Successes', $successes);\n" if $verbose;
    print "cqm->recordMetric('$testName---$suiteName', '$suiteClass', $iteration, $timestamp, $timestamp, 'Elapsed Time', $time);\n" if $verbose;

    $cqm->recordMetric("$testName---$suiteName", "$suiteClass", $iteration, $timestamp, $timestamp, "Total Errors", $errors);
    $cqm->recordMetric("$testName---$suiteName", "$suiteClass", $iteration, $timestamp, $timestamp, "Total Failures", $failures);
    $cqm->recordMetric("$testName---$suiteName", "$suiteClass", $iteration, $timestamp, $timestamp, "Total Tests Skipped", $skipped);
    $cqm->recordMetric("$testName---$suiteName", "$suiteClass", $iteration, $timestamp, $timestamp, "Total Tests", $tests);
    $cqm->recordMetric("$testName---$suiteName", "$suiteClass", $iteration, $timestamp, $timestamp, "Total Successes", $successes);
    $cqm->recordMetric("$testName---$suiteName", "$suiteClass", $iteration, $timestamp, $timestamp, "Elapsed Time", $time);
}

############################################################################
# This function processes the data previously extracted from a testcase
# record and to convert it to CQM recordMetric calls. The various fields 
# are taken from the map and converted to the appropriate metric type. Note
# that this method also is passed a reference to the containing testsuite
# for constructing a proper testLevelPath.
#
# Cases define the following fields
#    "classname" => 0,
#    "name"      => 1,
#    "time"      => 2,
############################################################################
sub recordCase {
    my ($cqm,$propMap,$suiteMap,$caseMap) = @_;

    # from test
    my $testName     = $propMap->{"test_nm"};
    my $testRunName  = $propMap->{"test_run_nm"};
    # from suite
    my $suiteName    = $suiteMap->{"name"};
    my $timestamp    = $suiteMap->{"timestamp"};
    # from case
    my $caseName     = $caseMap->{"name"};
    my $className    = $caseMap->{"classname"};
    my $priorityCode = $caseMap->{"priority"};


    # get time from case or fallback to suite
    my $time        = undef;
    if ( defined $caseMap->{"time"} ) {
        $time        = $caseMap->{"time"};
    }
    else {
        $time        = $suiteMap->{"time"};
    }

    if ( $time =~ m/:/ ) {
        $time = extractAsNumber($time); 
    }

# May opt for this if names are too ugly
#    if ( $suiteName =~ m/.*\.([^\.]*)$/ ) {
#        # last term in the suiteName/Class
#        $suiteName = $1;
#    }

    my $iteration   = 1;

    print "KEYS\n\t".join("\n\t",(sort keys %{$suiteMap}))."\n" if $debug;

    foreach my $key ( sort keys %{$caseMap} ) {
        # each of these is expected and recognized
        # we want notification if something else appears
        if ( $key eq "classname" ) {
        }
        elsif ( $key eq "name" ) {
        }
        elsif ( $key eq "time" ) {
        }
        elsif ( $key eq "priority" ) {
        }
        else {
            warn "Unrecoginized testCase key '$key'\n";
        }
    }

    if ( defined $priorityCode ) {
        $cqm->setPriorityCode($priorityCode);
    }

    # from the spock input file, it looks like if the testcases are run sequentially
    # then the start time for each testcase would be the timestamp below plus
    # the sum of the time(elapsed) for each testcase. However, that would mean
    # the complex logic of turning the timestamp into epoch seconds and adding a
    # small fraction and converting it back without error. So for now we will 
    # ignore that enhancement

    print "\$cqm->recordMetric('$testName---$suiteName---$caseName', '$className', $iteration, $timestamp, $timestamp, 'Elapsed Time', $time);\n" if $verbose;

    $cqm->recordMetric("$testName---$suiteName---$caseName", "$className", $iteration, $timestamp, $timestamp, "Elapsed Time", $time);
}

#############################################################################
#############################################################################
sub isValidList {
    my ( $list ) = @_;

    if ( $list eq "infrastructure_list"             ) { return 1; }
    if ( $list eq "project_list"                    ) { return 1; }
    if ( $list eq "release_event_list"              ) { return 1; }
    if ( $list eq "custom_test_run_attribute_list"  ) { return 1; }
    if ( $list eq "env_var_list"                    ) { return 1; }

    return 0;
}

#############################################################################
#############################################################################
sub isValidProp {
    my ( $prop ) = @_;

    my @names = (
        "broker",
        "department_nm",
        "normalize",
        "product_package_cd",
        "product_platform_cd",
        "promotion_stage_cd",
        "streaming",
        "support_email_id",
        "test_container_id",
        "test_container_nm",
        "test_desc",
        "test_result_cd",
        "test_result_url_txt",
        "test_run_end_dttm",
        "test_run_start_dttm",
        "test_segment_type_cd",
        "test_type_cd",
        "tested_product_nm",
        "tested_product_type_cd",
        "tested_product_version_no",
        "topic",
        "trace",
        "user_id",
        "verbose",
    );

    foreach my $name ( @names ) {
        if ( $name eq $prop ) { 
            return 1; 
        }
    }

    die "$prop is not a valid property name, legal names are\n\t".join("\n\t",@names)."\n";
    return 0;
}

############################################################################
# The main driver which is responsible for argument processing
############################################################################
sub main {

    my $dir = ".";
    my $testName = undef;
    my $defaultPropFile = "spock.properties";
    my $propFile = $defaultPropFile;
    my $configDir = undef;
    my $startTime = undef;
    my $endTime = undef;
    my $noProp = 0;
    my %setMap = ();    # Map of Key, Value
    my %appendMap = (); # Map of List
    my @clearList = (); # List of names

    my $nArgs = scalar(@ARGV);
    for ( my $i = 0 ; $i < $nArgs ; $i++ ) {
        my $opt = $ARGV[$i];
        
        if ( ( $opt eq "-h" || $opt eq "-help" || $opt eq "--help" ) )  {
            die("USAGE: ".basename($0)." -t TESTNAME -p PROPFILE -dir DIRECTORY\n"
                ."\t\t\t[-h] [-d] [-v] [-show] [-noprop] [-conf CONFIGDIR] \n"
                ."\t\t\t[-set PROP VALUE [-set ...]] [-clear LIST] [-append LIST KEY [VALUE] [-append ...]]\n"
                ."\n"
                ."\t-h|elp    - help\n"
                ."\t-d|ebug   - debug\n"
                ."\t-nogo     - execute but do not post to CQM\n"
                ."\t-v|erbose - verbose\n"
                ."\t-show     - shows JSON \n"
                ."\t-no|prop  - indicates all properties are included on command line and no properties file is required\n"
                ."\n"
                ."\t-dir|in|indir|input <directory> (where input files are found, default is .)\n"
                ."\n"
                ."\t-conf|ig|dir  <dir> name of config directory\n"
                ."\t-p|rop|erties <propFile> (file where properties are defined)\n"
                ."\n"
                ."\t-t|est|name   <testName>\n"
                ."\n"
                ."\t-set|_arg     <property> <value> - sets the value of the property <key> with the given <value>\n"
                ."\t-replace|_arg <property> <value> - backward compatibility name for set_arg\n"
                ."\n"
                ."\t-clear|_list  <list-name> - clears the named list of all values it may have acquired fromt the properties file\n"
                ."\t-append|_list <list-name> <key> [<value>] - appends to the named list the given key and value if present\n"
                ."\t\t\tThe env_var_list only accepts key, but all the other lists require key and value\n"
                ."\n"
                ."\t[deprecated] -start|time   <time> specify the test start time - overrides any value in property file\n"
                ."\t[deprecated] -end|time     <time> specify the test end time - overrides any value in property file\n"
                ."\t\t\tThe format of these time value is perl epoch time in milliseconds\n"
                ."\t\t\tUse: -set test_run_start_dttm <value> and -set test_run_end_dttm <value> instead.\n"
                );
        }

        # flag examples
        elsif ( $opt eq "-d" || $opt eq "-debug" )  {
            $debug = 1;
        }
        elsif ( $opt eq "-v" || $opt eq "-verbose" )  {
            $verbose = 1;
        }
        elsif ( $opt eq "-show" )  {
            CQMHelper::setShow();
        }
        elsif ($opt eq '-nogo' || $opt eq '-noGo' ) {
            $noGo = 1;
        }
        elsif ($opt eq '-no' || $opt eq '-noprop' || $opt eq '-noProp' ) {
            $noProp = 1;
        }
        # single arg examples
        elsif ( ( $opt eq "-dir"  || $opt eq "-indir" || $opt eq "-in"  || $opt eq "-input" ) && ($i+1) < $nArgs )  {
            $i++;
            $dir = $ARGV[$i];
        }
        elsif ( ( $opt eq "-p" || $opt eq "-prop"  || $opt eq "-properties" ) && ($i+1) < $nArgs )  {
            $i++;
            $propFile = $ARGV[$i];
        }
        elsif (($opt eq '-conf' || $opt eq "-config" || $opt eq "-configdir") && ($i+1) < $nArgs ) {
            $i++;
            $configDir = $ARGV[$i];
        }
        elsif ( ( $opt eq "-t" || $opt eq "-test" || $opt eq "-testname" ) && ($i+1) < $nArgs )  {
            $i++;
            $testName = $ARGV[$i];
        }
         elsif (($opt eq '-start' || $opt eq '-starttime' || $opt eq "-startTime" ) && ($i+1) < $nArgs ) {
            $i++;
            $startTime = $ARGV[$i];
            $setMap{test_run_start_dttm} = $startTime;
        }
        elsif (($opt eq '-end' || $opt eq '-endtime' || $opt eq "-endTime" ) && ($i+1) < $nArgs ) {
            $i++;
            $endTime = $ARGV[$i];
            $setMap{test_run_end_dttm} = $endTime;
            $lastTimestamp  = $endTime;
        }
        # set and replace are the same and apply to simple properties
        elsif (($opt eq '-set' || $opt eq '-setarg' || $opt eq '-setArg' || $opt eq "-set_arg" ||
                $opt eq '-replace' || $opt eq '-replacearg' || $opt eq '-replaceArg' || $opt eq "-replace_arg" ) && ($i+1) < $nArgs ) {
            $i++;
            my $key = $ARGV[$i];
            $i++;
            my $value = $ARGV[$i];

            if ( ! isValidProp($key) ) {
                die "$key is not a valid property\n";
            }
            print "Set $key = $value\n" if $debug;
            $setMap{$key} = $value;
        }
        elsif (($opt eq '-clear' || $opt eq '-clearlist' || $opt eq "-clear_list" ) && ($i+1) < $nArgs ) {
            $i++;
            my $list = $ARGV[$i];
            if ( ! isValidList($list) ) {
                die "$list is not a valid list\n";
            }
            push(@clearList, $list);
            print "Clear $list\n" if $debug;
        }
        elsif (($opt eq '-append' || $opt eq '-appendlist' || $opt eq '-appendList' || $opt eq "-append_list" ) && ($i+1) < $nArgs ) {
            $i++;
            my $list = $ARGV[$i];
            $i++;
            my $key = $ARGV[$i];
            my $value = undef;
            if ( $list ne "env_var_list" ) {
                $i++;
                $value = $ARGV[$i];
            }
            else {
                $value = $key;
            }

            if ( ! isValidList($list) ) {
                die "$list is not a valid list\n";
            }
            # if already seen the list will have a map entry
            # if new we must create one
            my $mapRef = $appendMap{$list};
            if ( !defined $appendMap{$list} ) {
                my %map = ();
                $mapRef = \%map;
                $appendMap{$list} = $mapRef;
            }
            $mapRef->{$key} = $value;
            print "Append $list $key = $value\n" if $debug;
        }
    }

    if ( ! defined $testName ) {
        die "USAGE: program requires -testname 'name' arguement\n";
    }

    if ( $noProp == 0 && ! defined $propFile ) {
        die("-propFile is a required argument\n");
    }

    if ( $noProp == 0 && ! -f "$propFile" ) {
        my $modifier = ( $propFile eq $defaultPropFile ) ? "Default" : "Specified";
        die "$modifier properties file '$propFile' does not exist\n";
    }

    my $propMap = ();
    #=======================================================
    # Set defaults if all args are passed on cmdline
    #=======================================================
    $propMap->{'test_segment_type_cd'} = "UNKNOWN";
    $propMap->{'verbose'} = 0;
    $propMap->{'trace'} = 0;
    $propMap->{'streaming'} = 0;
    $propMap->{'normalize'} = 0;

    #=======================================================
    # load properties from file
    #=======================================================
    my $found = 0;
    if ( $noProp == 0 ) {
        my @files = ();
        if ( defined $configDir ) {
            push(@files, "$configDir/$propFile" );
            push(@files, "$configDir/conf/$propFile" );
        }

        push(@files, "$propFile" );
        push(@files, "conf/$propFile" );

        foreach my $f ( @files ) {
            if ( -f "$f" ) {
                $found = 1;
                $propMap = readProperties($f);
                last;
            }
        }
    }

    #=======================================================
    # Apply command line overrides
    #=======================================================
    foreach my $key ( keys %setMap ) {
        my $value = $setMap{$key};
        print("Apply Set '$key' = '$value'\n") if $debug;
        $propMap->{$key} = $value;
    }

    foreach my $list ( @clearList ) {
        print("Apply Clear list '$list'\n") if $debug;
        $propMap->{$list} = undef;
    }

    foreach my $list ( keys %appendMap ) {
        my $mapRef = $appendMap{$list};
        my $listStr = "(";
        foreach my $key ( keys %{$mapRef} ) {
            my $value = $mapRef->{$key};
            if ( $list eq "env_var_list" ) {
                $listStr .= "\"$key\", ";
            }
            else {
                $listStr .= "[ \"$key\",  \"$value\" ], ";
            }
        }
        $listStr .= ")";

        print("Apply Append list '$list' = '$listStr'\n") if $debug;
        $propMap->{$list} = $listStr;
    }

#print("AFTER UPDATES properties\nMapKeys\n\t" .join("\n\t",keys %{$propMap})."\n");
#print("Exit\n"); exit(0);
    #=======================================================
    #=======================================================

    $propMap->{"test_nm"} = $testName;

    my @files = getFiles($dir);

    process($propMap, @files);
}

############################################################################
# the only immediately executable lines in this file that start the whole
# process
############################################################################

main();
exit(0);
