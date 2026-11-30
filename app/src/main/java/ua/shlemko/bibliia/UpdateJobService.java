package ua.shlemko.bibliia;
import android.app.job.JobParameters;
import android.app.job.JobService;
import android.os.Handler;
import android.os.Looper;

public final class UpdateJobService extends JobService {
    private JobParameters active;
    @Override public boolean onStartJob(JobParameters params){
        active=params;
        new Thread(()->{
            UpdateChecker.Result result=UpdateChecker.check(getApplicationContext(),false);
            new Handler(Looper.getMainLooper()).post(()->{
                if(active!=params)return;
                active=null;
                UpdateChecker.notifyUpdate(getApplicationContext(),result);
                jobFinished(params,false);
            });
        },"bibliia-daily-update").start();
        return true;
    }
    @Override public boolean onStopJob(JobParameters params){active=null;return false;}
}
