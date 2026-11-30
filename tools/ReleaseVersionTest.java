package ua.shlemko.bibliia;
public final class ReleaseVersionTest {
    private static void check(String a,String b,int expected){
        if(Integer.signum(ReleaseVersion.compare(a,b))!=expected)throw new AssertionError(a+" vs "+b);
    }
    public static void main(String[] args){
        check("v3.0.0-rc.17","3.0.0-rc.16",1);
        check("3.0.0-rc.9","3.0.0-rc.10",-1);
        check("3.0.0","3.0.0-rc.99",1);
        check("2.0.1","3.0.0-rc.17",-1);
        check("v3.0.0","3.0.0",0);
        check("garbage","3.0.0",-1);
        check("3.0.1-rc.1","3.0.0",1);
        System.out.println("Release version ordering passed");
    }
}
