package ua.shlemko.bibliia;

import android.Manifest;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.job.JobInfo;
import android.app.job.JobScheduler;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.TimeUnit;
import java.util.regex.Pattern;

/** Network access is limited to public release metadata. No reader data is transmitted. */
final class UpdateChecker {
    static final int JOB_ID = 83417;
    private static final long DAY = TimeUnit.DAYS.toMillis(1);
    private static final String API = "https://api.github.com/repos/famous37/bibliia-upckp-android/releases?per_page=30";
    private static final String RELEASES = "https://github.com/famous37/bibliia-upckp-android/releases";
    private static final String CHANNEL = "bibliia_updates";
    private static final Pattern TAG = Pattern.compile("v?\\d{1,5}\\.\\d{1,5}\\.\\d{1,5}(?:-rc\\.\\d{1,5})?");
    private static boolean running;
    static final class Result {
        final String current, latest, url;
        final boolean error, busy;
        Result(String current, String latest, String url, boolean error, boolean busy) {
            this.current=current; this.latest=latest; this.url=url; this.error=error; this.busy=busy;
        }
        boolean available(){return url!=null;}
    }
    static String version(Context context) {
        try {return context.getPackageManager().getPackageInfo(context.getPackageName(),0).versionName;}
        catch(PackageManager.NameNotFoundException e){return "";}
    }
    private static SharedPreferences prefs(Context c){return c.getSharedPreferences("release_updates",Context.MODE_PRIVATE);}
    static boolean enabled(Context c){return prefs(c).getBoolean("enabled",true);}
    static void setEnabled(Context c,boolean enabled){
        prefs(c).edit().putBoolean("enabled",enabled).apply();
        JobScheduler jobs=c.getSystemService(JobScheduler.class);
        if(!enabled&&jobs!=null)jobs.cancel(JOB_ID);
        else if(enabled)schedule(c);
    }
    static void schedule(Context c) {
        JobScheduler jobs=c.getSystemService(JobScheduler.class);
        if(!enabled(c)||jobs==null||jobs.getPendingJob(JOB_ID)!=null)return;
        jobs.schedule(new JobInfo.Builder(JOB_ID,new ComponentName(c,UpdateJobService.class))
            .setRequiredNetworkType(JobInfo.NETWORK_TYPE_ANY).setPersisted(true).setPeriodic(DAY).build());
    }
    static String status(Context c){
        SharedPreferences p=prefs(c);
        String latest=p.getString("available","");
        if(ReleaseVersion.compare(latest,version(c))>0)return "Доступна версія "+latest;
        long checked=p.getLong("success",0);
        return checked==0?"Оновлення ще не перевірялися":"Остання перевірка: "+java.text.DateFormat.getDateTimeInstance(java.text.DateFormat.SHORT,java.text.DateFormat.SHORT).format(new java.util.Date(checked));
    }
    static Result check(Context c,boolean manual){
        String current=version(c);
        synchronized(UpdateChecker.class){
            long now=System.currentTimeMillis(),previous=prefs(c).getLong("attempt",0);
            if(running||(!manual&&(!enabled(c)||(previous<=now&&now-previous<DAY))))return new Result(current,null,null,false,true);
            running=true;prefs(c).edit().putLong("attempt",now).apply();
        }
        HttpURLConnection connection=null;
        try{
            connection=(HttpURLConnection)new URL(API).openConnection();
            connection.setConnectTimeout(10000);connection.setReadTimeout(12000);
            connection.setInstanceFollowRedirects(false);
            connection.setRequestProperty("Accept","application/vnd.github+json");
            connection.setRequestProperty("User-Agent","Bibliia-Android");
            if(connection.getResponseCode()!=200)throw new java.io.IOException("Release HTTP error");
            ByteArrayOutputStream out=new ByteArrayOutputStream();
            try(InputStream in=connection.getInputStream()){
                byte[] block=new byte[8192];int n;
                while((n=in.read(block))!=-1){if(out.size()+n>2*1024*1024)throw new java.io.IOException("Response too large");out.write(block,0,n);}
            }
            JSONArray releases=new JSONArray(new String(out.toByteArray(),StandardCharsets.UTF_8));
            String best=current,tag=null;
            boolean allowPrerelease=current.contains("-rc.");
            for(int i=0;i<releases.length();i++){
                JSONObject release=releases.getJSONObject(i);
                String candidate=release.optString("tag_name");
                if(release.optBoolean("draft")||!TAG.matcher(candidate).matches()||
                        (!allowPrerelease&&(release.optBoolean("prerelease")||candidate.contains("-rc.")))||
                        ReleaseVersion.compare(candidate,best)<=0)continue;
                JSONArray assets=release.optJSONArray("assets");
                if(assets==null)continue;
                String expected="Bibliia-UPCKP-"+candidate.replaceFirst("^v","")+".apk";
                boolean hasApk=false;
                for(int j=0;j<assets.length();j++){
                    JSONObject asset=assets.optJSONObject(j);
                    if(asset!=null&&expected.equals(asset.optString("name"))&&"uploaded".equals(asset.optString("state"))&&asset.optLong("size")>0){hasApk=true;break;}
                }
                if(hasApk){best=candidate;tag=candidate;}
            }
            prefs(c).edit().putLong("success",System.currentTimeMillis()).putString("available",tag==null?"":best.replaceFirst("^v","")).apply();
            return new Result(current,best,tag==null?null:RELEASES+"/tag/"+tag,false,false);
        }catch(Exception e){return new Result(current,null,null,true,false);}
        finally{if(connection!=null)connection.disconnect();synchronized(UpdateChecker.class){running=false;}}
    }
    static Intent releaseIntent(String url){return new Intent(Intent.ACTION_VIEW,Uri.parse(url)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);}
    static void notifyUpdate(Context c,Result result){
        if(!enabled(c)||!result.available())return;
        NotificationManager nm=c.getSystemService(NotificationManager.class);
        if(nm==null||!nm.areNotificationsEnabled()|| (Build.VERSION.SDK_INT>=33&&c.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)!=PackageManager.PERMISSION_GRANTED))return;
        if(result.latest.equals(prefs(c).getString("notified","")))return;
        nm.createNotificationChannel(new NotificationChannel(CHANNEL,"Оновлення Біблії",NotificationManager.IMPORTANCE_DEFAULT));
        PendingIntent intent=PendingIntent.getActivity(c,JOB_ID,releaseIntent(result.url),PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
        try{
            nm.notify(JOB_ID,new Notification.Builder(c,CHANNEL).setSmallIcon(android.R.drawable.stat_sys_download_done)
                .setContentTitle("Доступне оновлення Біблії").setContentText("Версія "+result.latest.replaceFirst("^v",""))
                .setContentIntent(intent).setAutoCancel(true).build());
            prefs(c).edit().putString("notified",result.latest).apply();
        }catch(SecurityException ignored){}
    }
}
