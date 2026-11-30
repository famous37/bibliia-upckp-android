package ua.shlemko.bibliia;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
final class ReleaseVersion {
    private static final Pattern VERSION=Pattern.compile("v?(\\d{1,5})\\.(\\d{1,5})\\.(\\d{1,5})(?:-rc\\.(\\d{1,5}))?");
    private static int[] parse(String value){
        if(value==null)return null;
        Matcher m=VERSION.matcher(value);
        if(!m.matches())return null;
        return new int[]{Integer.parseInt(m.group(1)),Integer.parseInt(m.group(2)),Integer.parseInt(m.group(3)),m.group(4)==null?Integer.MAX_VALUE:Integer.parseInt(m.group(4))};
    }
    static int compare(String a,String b){
        int[] x=parse(a),y=parse(b);
        if(x==null)return y==null?0:-1;
        if(y==null)return 1;
        for(int i=0;i<x.length;i++){int result=Integer.compare(x[i],y[i]);if(result!=0)return result;}
        return 0;
    }
}
