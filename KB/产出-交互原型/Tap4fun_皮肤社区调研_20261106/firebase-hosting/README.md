Firebase Hosting 接管入口

现行网址：https://tavern-legend-survey.web.app/
项目：calm-repeater-489707-n1；独立site：tavern-legend-survey；不绑定账单，免费静态Hosting。

发布文件只有 ../public-release/index.html；deployment.json 是site/version/release唯一状态，deploy.py采用官方REST，可复用已保存操作。token只从gcloud内部读取到内存，不保存到项目或前端。不要重建Google Forms，不动原gws凭据和OAuth客户端。具体验证及期限依赖见项目README最新章节。
