@echo on
@echo samples   1>&2
python spockParser.py -p spock.py.properties -t dummy -nogo -show -in samples -lxml
@echo sample2   1>&2
python spockParser.py -p spock.py.properties -t dummy -nogo -show -in sample2 -lxml
@echo sample3   1>&2
python spockParser.py -p spock.py.properties -t dummy -nogo -show -in sample3 -lxml
@echo sample4   1>&2
python spockParser.py -p spock.py.properties -t dummy -nogo -show -in sample4 -lxml
@echo sample6   1>&2
python spockParser.py -p spock.py.properties -t dummy -nogo -show -in sample6 -lxml
@echo dakota    1>&2
python spockParser.py -p spock.py.properties -t dummy -nogo -show -in dakota  -lxml
@echo anuja 1>&2
python spockParser.py -p spock.py.properties -t dummy -nogo -show -in anuja -lxml
@echo allison   1>&2
python spockParser.py -p spock.py.properties -t dummy -nogo -show -in allison -lxml


@echo paul  1>&2
python spockParser.py -p spock.py.properties -t dummy -nogo -show -in paul -lxml
@echo don   1>&2
python spockParser.py -p spock.py.properties -t dummy -nogo -show -in don -lxml
@echo sample5   1>&2
python spockParser.py -p spock.py.properties -t dummy -nogo -show -in sample5 -lxml

@echo done  1>&2
