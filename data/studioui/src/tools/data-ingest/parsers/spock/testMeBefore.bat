@echo on
@echo samples   1>&2
python spockParser.py-previous -p spock.py.properties -t dummy -nogo -show -in samples 
@echo sample2   1>&2
python spockParser.py-previous -p spock.py.properties -t dummy -nogo -show -in sample2 
@echo sample3   1>&2
python spockParser.py-previous -p spock.py.properties -t dummy -nogo -show -in sample3 
@echo sample4   1>&2
python spockParser.py-previous -p spock.py.properties -t dummy -nogo -show -in sample4 
@echo sample6   1>&2
python spockParser.py-previous -p spock.py.properties -t dummy -nogo -show -in sample6 
@echo dakota    1>&2
python spockParser.py-previous -p spock.py.properties -t dummy -nogo -show -in dakota 
@echo anuja 1>&2
python spockParser.py-previous -p spock.py.properties -t dummy -nogo -show -in anuja 
@echo allison   1>&2
python spockParser.py-previous -p spock.py.properties -t dummy -nogo -show -in allison 


@rem old has exception
@rem @echo paul  1>&2
@rem python spockParser.py-previous -p spock.py.properties -t dummy -nogo -show -in paul 

@echo don   1>&2
python spockParser.py-previous -p spock.py.properties -t dummy -nogo -show -in don 
@echo sample5   1>&2
python spockParser.py-previous -p spock.py.properties -t dummy -nogo -show -in sample5 


@echo done  1>&2
