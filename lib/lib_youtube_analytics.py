from googleapiclient.errors import HttpError
import sys
import json

def get_video_analytics_data(youtube_analytics, video_ids, start_date, end_date):
    video_analytics_data = {}
    
    video_ids_str = ",".join(video_ids)

    try:
        request = youtube_analytics.reports().query(
            ids='channel==MINE',
            startDate=start_date,
            endDate=end_date,
            metrics='views,estimatedMinutesWatched,averageViewDuration,subscribersGained',
            dimensions='video',
            filters=f'video=={video_ids_str}'
        )
        response = request.execute()

        if 'rows' in response:
            for row in response['rows']:
                video_id = row[0]
                views = row[1]
                estimated_minutes_watched = row[2]
                average_view_duration = row[3]
                subscribers_gained = row[4]
                
                video_analytics_data[video_id] = {
                    'estimatedMinutesWatched': estimated_minutes_watched,
                    'averageViewDuration': average_view_duration,
                    'subscribersGained': subscribers_gained
                }
        return video_analytics_data

    except HttpError as e:
        if e.resp.status == 403:
            try:
                error_details = json.loads(e.content.decode('utf-8'))
                reason = error_details.get('error', {}).get('errors', [{}])[0].get('reason')
                if reason == 'accessNotConfigured' or 'API has not been used' in str(e.content):
                    print("\n[設定エラー] YouTube Analytics APIが有効になっていません。", file=sys.stderr)
                    print("この機能を利用するには、Google Cloud PlatformでAPIを有効にする必要があります。", file=sys.stderr)
                    print("\n--- 解決手順 ---", file=sys.stderr)
                    print("1. https://console.cloud.google.com/apis/library/youtubeanalytics.googleapis.com にアクセス", file=sys.stderr)
                    print("2. このツールで使用しているプロジェクトを選択", file=sys.stderr)
                    print("3. 「有効にする」ボタンをクリック", file=sys.stderr)
                    print("4. 5分ほど待ってから、再度このスクリプトを実行してください。", file=sys.stderr)
                    sys.exit(1)
            except (json.JSONDecodeError, KeyError, IndexError):
                pass
        
        print(f"\nAnalytics APIエラーが発生しました: {e}", file=sys.stderr)
        return {}
    except Exception as e:
        print(f"\nAnalyticsデータ取得中に予期せぬエラーが発生しました: {e}", file=sys.stderr)
        return {}