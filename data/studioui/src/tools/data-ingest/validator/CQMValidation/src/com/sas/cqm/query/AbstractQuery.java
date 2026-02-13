package com.sas.cqm.query;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Map.Entry;
import java.util.concurrent.atomic.AtomicBoolean;

//===========================================================================
//===========================================================================
abstract public class AbstractQuery implements Query {

	public static final String COUNT_COLUMN = "COUNT(*) as count";
	//---------------------------------------------------------------------------
	//---------------------------------------------------------------------------
	public enum Selection {
		LIST,
		COUNT;
	};
	
	//---------------------------------------------------------------------------
	//---------------------------------------------------------------------------
	protected Selection selection = Selection.COUNT;
	public String baseTable;
	protected int limit = 10;
	
	//===========================================================================
	// CTOR
	//===========================================================================
	public AbstractQuery(String t) {
		baseTable = t;
	}

	//===========================================================================
	//===========================================================================
	public String getSql(String schema) {
		String select = getSelect();
		String from = getFrom(schema);
		String where = getWhere(schema);
		if ( where != null && where.trim().length() > 0 ) {
			return "SELECT\n\t"+select+"\nFROM\n\t"+from+"\nWHERE\n\t"+where+"\n"+getGroup(schema)+""+getOrder(schema)+"LIMIT "+limit;
		}
		else {
			return "SELECT\n\t"+select+"\nFROM\n\t"+from+"\n"+getGroup(schema)+""+getOrder(schema)+"LIMIT "+limit;
		}
	}
	
	//===========================================================================
	//===========================================================================
	public String getSelect() {
		return (selection == Selection.LIST ? " * " : "COUNT(*)");
	}

	//===========================================================================
	//===========================================================================
	public String getSelect(ArrayList<String> requestColumns ) {

//		if ( selection == Selection.LIST ) {
//			requestColumns.add(COUNT_COLUMN);
//		}
		
		String cols = requestColumns.toString();
		cols = cols.substring(1,cols.length()-1);	// trim [ & ] off each end
		String parts[] = cols.split(",");
		StringBuilder strbuf = new StringBuilder();
		int i = 0;
		for ( String p : parts ) {
			if ( i != 0 ) {
				strbuf.append(",");
			}
			i++;
			if ( i % 4 == 0 ) {
				strbuf.append("\n\t\t");
			}
			strbuf.append(p);
		}
		cols = strbuf.toString();
		
		final String select;
		if ( selection == Selection.COUNT ) {
			select = "COUNT(" + "DISTINCT CONCAT_WS(' - ',"+cols + "))";
		}
		else {
			select= "DISTINCT "+cols;
		}
		
		return select;
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String getGroup(String schema) {
		return "";
	}

	//===========================================================================
	//===========================================================================
	public String getGroup(ArrayList<String> requestColumns ) {
		if ( selection == Selection.COUNT ) {
			return "";
		}
		
		String cols = requestColumns.toString();
		cols = cols.substring(1,cols.length()-1);	// trim [ & ] off each end
		
		final String group= "GROUP BY "+cols+"\n";
		return group;
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String getOrder(String schema) {
		return "";
	}

	//===========================================================================
	//===========================================================================
	public String getOrder(ArrayList<String> requestColumns ) {
		if ( selection == Selection.COUNT ) {
			return "";
		}
		
		String cols = requestColumns.toString();
		cols = cols.substring(1,cols.length()-1);	// trim [ & ] off each end
		
		final String order= "ORDER BY "+cols+"\n";
		return order;
	}

	//===========================================================================
	// used when there are multiple starting points for query
	// eg. test_run_error and test_level_error are both error queries
	//===========================================================================
	protected void setBaseTable(String n) {
		baseTable = n;
	}

	//===========================================================================
	//===========================================================================
	public String getFrom(String schema) {
		return getFrom(schema,null);
	}

	//===========================================================================
	//===========================================================================
	public String getFrom(String schema, String alias) {
		return schema+"."+baseTable + (alias != null ? alias : "");
	}
	
	//===========================================================================
	//===========================================================================
	public String getWhere(String schema) {
		return "";
	}
	
	//===========================================================================
	//===========================================================================
	public void setLimit(int lim) {
		limit = lim;
	}

	//===========================================================================
	//===========================================================================
	public int getLimit() {
		return limit;
	}

	//===========================================================================
	//===========================================================================
	public void setList() {
		selection = Selection.LIST;
	}

	//===========================================================================
	//===========================================================================
	public void setCount() {
		selection = Selection.COUNT;
	}

	//===========================================================================
	//===========================================================================
	public boolean isList() {
		return selection == Selection.LIST;
	}

	//===========================================================================
	//===========================================================================
	public boolean isCount() {
		return selection == Selection.COUNT;
	}

	//===========================================================================
	// add toString
	//===========================================================================
	static public String add(String title, String value) {
		if ( value != null ) {
			return ",\n\t"+title+"=" + value ;
		}
		return "";
	}
	//===========================================================================
	// add toString
	//===========================================================================
	static public String add(String title, Map<String,String> map) {
		if ( map != null ) {
			// could improve this by iterating the map \n\tKEY=value\n
			return ",\n\t"+title+"=" + map ;
		}
		return "";
	}

//	//===========================================================================
//	// add toString - not used
//	//===========================================================================
//	static public String add(String title, List<String> list) {
//		if ( list != null && list.size() > 0 ) {
//			return ",\n\t"+title+"=" + list ;
//		}
//		return "";
//	}

	//===========================================================================
	// add Filter Indirect
//			String op = "=";
//			if ( testLevelPath.contains("%") ) {
//				op = "LIKE";
//			}
//			where += "test_metric.test_run_id IN(\n\t\tSELECT\n\t\t\ttest_run_id FROM "
//						+schema+".test_run\n\t\tWHERE\n\t\t\ttest_run.test_run_nm "+op+" '"+testRunName+"' )";
//			where += "test_metric.test_id IN (\n\t\tSELECT\n\t\t\ttest_id FROM "
//						+schema+".test_base\n\t\tWHERE\n\t\t\t test_base.test_nm "+op+" '"+testName+"' )";
//			where += "\n\tAND test_metric.test_level_id IN (\n\t\tSELECT\n\t\t\ttest_level_id FROM "
//						+schema+".test_level\n\t\tWHERE\n\t\t\t test_level.test_level_path_txt "+op+" '"+testLevelPath+"' )";
	//===========================================================================
//	public String addFI(String schema, String baseColumn, String altTable, String altColumn, String value, AtomicBoolean first) {
//		return addFI(schema, baseTable, baseColumn, altTable, altColumn, value, first);
//	}
//
//	//===========================================================================
//	//===========================================================================
//	public String addFI(String schema, String overrideBaseTable, String baseColumn, String altTable, String altColumn, String value, AtomicBoolean first) {
//		if ( value != null && value.trim().length() > 0 ) {
//			String op = "=";
//			if ( value.contains("%") ) {
//				op = "LIKE";
//			}
//			String prefix = "\n\t";
//			if ( ! first.get() ) {
//				prefix += "AND";
//			}
//			first.set(false);
//			return prefix+" "+overrideBaseTable+"."+baseColumn+" IN (\n\t\tSELECT\n\t\t\tDISTINCT "+baseColumn+" FROM "
//						+schema+"."+altTable+"\n\t\tWHERE\n\t\t\t "+altTable+"."+altColumn+" "+op+" '"+value+"'\n\t\t)";
//		}
//		return "";
//	}

//	//===========================================================================
//	// add Filter
//	//===========================================================================
//	public String addF(Object table,String column, String value) {
//		if ( value != null && value.trim().length() > 0 ) {
//			String op = "=";
//			if ( value.contains("%") ) {
//				op = "LIKE";
//			}
//			return "\n\tAND "+table+"."+column+" "+op+" '"+value+"'";
//		}
//		return "";
//	}

	//===========================================================================
	// add Filter
	//===========================================================================
	public String addF(Object table,String column, String value, AtomicBoolean first, String comment) {
		if ( value != null && value.trim().length() > 0 ) {
			String op = "=";
			if ( value.contains("%") ) {
				op = "LIKE";
			}
			String cond = "";
			if ( !first.get() ) {
				cond = "AND ";
			}
			first.set(false);
			return "\n\t"+cond+" "+table+"."+column+" "+op+" '"+value+"'   -- "+comment;
		}
		return "";
	}

	//===========================================================================
	// add Filter
	//===========================================================================
	public String addF(Object table, String column, Map<String, String> map, AtomicBoolean firstCondition, String comment) {
		StringBuilder strbuf = new StringBuilder();

		if ( map.size() > 0 ) {
			String opCond = "";
			if ( ! firstCondition.get() ) {
				opCond = "AND";
			}
			firstCondition.set(false);

			strbuf.append("\n\t"+opCond+" "+table+".").append(column).append(" IS NOT NULL\n\tAND (");
			boolean first = true;
		
			for ( Entry<String,String> e : map.entrySet() ) {
				String key = e.getKey();
				String value = e.getValue();

				if ( key  != null && key.trim().length() > 0 &&
					value != null && value.trim().length() > 0 ) {
					
					if ( ! first ) {
						strbuf.append("\n\tOR ");
					}
					first = false;

					String op = "=";
					if ( value.contains("%") ) {
						op = "LIKE";
					}
					strbuf  .append("\n\t"+table+".")
							.append(column)
							.append(" ->> ")
							.append("'")
							.append(key)
							.append("' ")
							.append(op)
							.append(" '")
							.append(value)
							.append("' ");
				}
			}
			strbuf.append("\n\t)	-- "+comment+"\n");
		}

		return strbuf.toString();
	}

	//===========================================================================
	// add toString
	//===========================================================================
	protected String addF(Object table, String column, List<String> list, AtomicBoolean firstCondition, String comment) {
		if ( list != null && list.size() > 0 ) {
			String opCond = "";
			if ( ! firstCondition.get() ) {
				opCond = "AND";
			}
			firstCondition.set(false);

			String s = "\n\t"+opCond+" ( ";
			boolean first = true;
			for ( String value: list ) {
				String op = "=";
				if ( value.contains("%") ) {
					op = "LIKE";
				}
				if ( ! first ) {
					s += "\n\tOR ";
				}
				first = false;
				s +=table+"."+column+" "+op+" '"+value+"'";
			}
			s += " )";
			return s;
		}
		return "";
	}

}
