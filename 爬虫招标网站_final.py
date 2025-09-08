#!/usr/bin/env python
# coding: utf-8

# In[ ]:


# 2021_11_15 23:26 最后整合
import schedule
import time
import re
import pandas as pd
import urllib
import random
import pymysql
from bs4 import BeautifulSoup
from sqlalchemy import create_engine
import pymysql
import sqlalchemy

def main():
    
    #爬取网页函数
    def askurl(a):
        head={"User-Agent": "Mozilla / 5.0(Windows NT 10.0; Win64; x64) AppleWebKit / 537.36(KHTML, like Gecko) Chrome / 80.0.3987.122  Safari / 537.36"}
        request=urllib.request.Request(a,headers=head)
        html=""
        response=urllib.request.urlopen(request)
        html=response.read().decode("utf-8")
        return html
    #解析网页函数
    def anahtml(html):
        return BeautifulSoup(html,"html.parser")
    
    #获取需要爬取页面
    print("正式爬取作业开始！")
    url=["http://www.ccgp.gov.cn/cggg/zygg/index.htm"]
    for i in range(0,24,1):
        url1=f"http://www.ccgp.gov.cn/cggg/zygg/index_{i}.htm"
        url.append(url1)
    
    print("爬取网页获取内容开始")
    
    # 爬取网页并汇总内容
    html=""
    for i in url:
        html+=askurl(i)
        time.sleep(random.random()*5)
    soup=anahtml(html)
    
    #定义正则表达式
    find_tenderingtype=re.compile(r'<em rel="bxlx">(.*?)',re.DOTALL)
    find_area=re.compile(r'地域：<em>(.*?)</em>')
    find_purchaser=re.compile(r'采购人：<em>(.*?)</em>')
    find_url=re.compile(r'href="(.*?)"')
    find_title=re.compile(r'title="(.*?)"')
    find_announcement_time=re.compile(r'发布时间：<em>(.*?)</em>')   

    #解析网页并储存到 data中

    data3=[]
    for item in soup.find_all("li",class_=False,id=False):
        data2=[]
        res1=item.find_all("a",href=re.compile("\.\/"),target=True,title=True,class_=False,id=False)
        a=re.findall(find_url,str(res1))
        for i in a:
            url="http://www.ccgp.gov.cn/cggg/zygg/"+i
        data2.append(url)
        
        #提取 正文内容
        
        url_content=askurl(url)
        soup2=anahtml(url_content)
        
        text=soup2.find(class_="vF_detail_content_container").find_all(text=True)
        content=""
        for i in text:
            if i!=" " :
                content+=i
        data2.append(content)
     
        title=re.findall(find_title,str(res1))
        data2.append(title)
        # 后几个字段
        resu=item.find_all("em")
        for i in item.find_all("em"):
            data2.extend(i)
        
        collect_time=time.strftime("%Y-%m-%d %H:%M",time.localtime(time.time()))
        data2.append(collect_time)
        
        collect_source="中央政府采购网"
        data2.append(collect_source)
        data3.append(data2)
    
    

    #利用pd.DataFrame 表示数据，方便转入sql数据库
    a=pd.DataFrame(data3,columns=["url","content","title","tenderingtype","announcement_time","area","purchaser","collect_time","collect_source"])
    result=a.dropna(how="any",subset=["collect_source","collect_time"])
    result["id"]=[i for i in range(1,len(result)+1)]
    
    print("数据抽取结束")
    
    # 创建并连接sql数据库
    
    # 创建连接
    conn = pymysql.connect(host='localhost',user='root',password='gxb980312!',charset='utf8mb4')
    # 创建游标
    cursor = conn.cursor()
 
    # 创建数据库的sql(如果数据库存在就不创建，防止异常)
    sql = "CREATE database IF NOT EXISTS tender" 
    # 执行创建数据库的sql
    cursor.execute(sql)
    cursor.close()
    conn.close()
    
    engine=create_engine("mysql+pymysql://root:gxb980312!@localhost:3306/tender")
    result.to_sql("result",engine,schema="tender",if_exists="replace",index=False,
                dtype={'id': sqlalchemy.types.Integer(),
                       'url':  sqlalchemy.types.String(length=200),
                       'content':  sqlalchemy.types.Text(),
                       'title':  sqlalchemy.types.String(length=200),
                       'tenderingtype': sqlalchemy.types.String(length=50),
                       'announcement_time': sqlalchemy.types.DateTime(),
                 'area': sqlalchemy.types.String(length=50),
                 'purchaser':  sqlalchemy.types.String(length=200),
                 "collect_time":sqlalchemy.types.DateTime(),
                 "collect_source":sqlalchemy.types.String(length=50)
                 })
    print("数据添加到数据库结束")
    da=time.strftime("%Y-%m-%d %H:%M:%S",time.localtime(time.time()))
    print(f"{da}爬取结束！")

schedule.every().day.at("10:08").do(main)
while True:
    schedule.run_pending()
    time.sleep(1)

