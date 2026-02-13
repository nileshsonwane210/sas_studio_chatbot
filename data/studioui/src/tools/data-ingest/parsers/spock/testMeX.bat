@echo on
@echo samples   1>&2
python spockParser.py -p spock.py.properties -t dummy -nogo -show -in samples -xml
@echo sample2   1>&2
python spockParser.py -p spock.py.properties -t dummy -nogo -show -in sample2 -xml
@echo sample3   1>&2
python spockParser.py -p spock.py.properties -t dummy -nogo -show -in sample3 -xml
@echo sample4   1>&2
python spockParser.py -p spock.py.properties -t dummy -nogo -show -in sample4 -xml
@echo sample6   1>&2
python spockParser.py -p spock.py.properties -t dummy -nogo -show -in sample6 -xml
@echo dakota    1>&2
python spockParser.py -p spock.py.properties -t dummy -nogo -show -in dakota -xml
@echo anuja 1>&2
python spockParser.py -p spock.py.properties -t dummy -nogo -show -in anuja -xml
@echo allison   1>&2
python spockParser.py -p spock.py.properties -t dummy -nogo -show -in allison -xml


@rem old has exception processing 
@rem @echo paul  1>&2
@rem python spockParser.py -p spock.py.properties -t dummy -nogo -show -in paul -xml

@echo don   1>&2
python spockParser.py -p spock.py.properties -t dummy -nogo -show -in don -xml
@echo sample5   1>&2
python spockParser.py -p spock.py.properties -t dummy -nogo -show -in sample5 -xml

@echo done  1>&2
