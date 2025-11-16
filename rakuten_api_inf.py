## QIITA投稿記事で使用した python スクリプト
##--------------------------------------------------
##-- ◆ ライブラリ設定
##--------------------------------------------------
import requests
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import statistics

##--------------------------------------------------
##-- ◆ 関数定義1：データ処理機能
##--------------------------------------------------
def data_treatment(val_list,category,round_num) :
	plt.rcParams['font.family']='MS Gothic'
	plt.rcParams['figure.figsize']=[8,6]
	plt.rcParams['font.size']=17
	fig_name = "分布図"+ "_"  + category + "_" + area_name + ".png"
	title_name = "分布図"+ "_"  + category + "_" + area_name 
	xpos=np.arange(len(val_list))
	plt.title(title_name)
	plt.bar(xpos,val_list)
	plt.savefig(fig_name)
	plt.close()

	val_ave = statistics.mean(val_list)
	val_rou = round(val_ave,round_num)
	return val_rou

##--------------------------------------------------
##-- ◆ 関数定義2：API制御
##--------------------------------------------------
def api_inf():
	try:
		response = requests.get(DOMIN_URL,params)
		response.raise_for_status()
		print("リクエスト成功（レスポンスコードは 2xx です）")
		
		result=response.json()
		hotels_detail = result['hotels']
		df_local = pd.DataFrame()
		
		for i, hotel in enumerate(hotels_detail) :
			hotel_info = hotel['hotel'][0]['hotelBasicInfo']
			tmp_data = pd.DataFrame(hotel_info, index=[i])
			df_local = pd.concat([df_local, tmp_data])
		return df_local
		
	except requests.exceptions.HTTPError as e:
		print(f"HTTPエラーが発生しました: {e}")
		print(f"ステータスコード: {e.response.status_code}")
		
	except requests.exceptions.RequestException as e:
		print(f"リクエスト中にエラーが発生しました: {e}")


##############################################
##############################################
# ◆メイン処理の開始
##############################################
##############################################

##--------------------------------------------------
##-- ◆ 1 .  初期入力設定
##--------------------------------------------------
DOMIN_URL = 'https://app.rakuten.co.jp/services/api/Travel/SimpleHotelSearch/20170426'
APP_ID='1111111111111111111'
area_info_list = {
	'横浜': ['kanagawa','yokohama'],
	'那覇': ['okinawa','nahashi'],
	'帯広': ['hokkaido','obihiro']
}

##--------------------------------------------------
##-- ◆ 2 .  都市データ取得LOOP (開始)
##--------------------------------------------------
each_city_hotels=[]

for area_name, code_list in area_info_list.items() :

	##--------------------------------------------------
	##-- ◆ 3 .  リクエスト・パラメータ設定
	##--------------------------------------------------
	params ={
		'format': 'json',
		'largeClassCode': 'japan',
		'middleClassCode': code_list[0],
		'smallClassCode': code_list[1],
		'page': 1,
		'hits': 30,
		'applicationId':  APP_ID
	}
	
	##--------------------------------------------------
	##-- ◆ 4 .  API制御
	##--------------------------------------------------
	df = pd.DataFrame()
	df = api_inf()
	
	##--------------------------------------------------
	##-- ◆ 5 .  ホテル情報のファイル出力
	##--------------------------------------------------
	csv_filen_name =  "ホテル一覧_"+ area_name + ".csv"
	df=df[['hotelName','hotelInformationUrl','hotelMinCharge','telephoneNo','reviewAverage']]
	df.rename(columns={'hotelName':'ホテル名','hotelInformationUrl':'ホテルURL','hotelMinCharge':'最低料金','telephoneNo':'電話番号','reviewAverage':'レビュー評価'}).to_csv(csv_filen_name,index=False,encoding='utf-8-sig')
	
	csv_filen_name_t10 =  "ホテル_レビュー評価_Top10_"+ area_name + ".csv"
	df2=df[['hotelName','hotelMinCharge','reviewAverage']]
	df2=df2.sort_values(by=['reviewAverage','hotelMinCharge'],ascending=[False, True]).head(10)
	df2.rename(columns={'hotelName':'ホテル名','hotelMinCharge':'最低料金','reviewAverage':'レビュー評価'}).to_csv(csv_filen_name_t10,index=False,encoding='utf-8-sig')
	
	##--------------------------------------------------
	##-- ◆ 6 .  データのフォーマット変換
	##--------------------------------------------------
	df3=df[['hotelName','hotelMinCharge','reviewAverage']]
	
	[[index,row] for index, row  in df3.iterrows()]
	[row for row in df3.itertuples()]
	
	ave_list=[]
	chg_list=[]
	for row in df3.itertuples():
		ave_list.append(row[3])
		chg_list.append(row[2])
	
	##--------------------------------------------------
	##-- ◆ 7 .  データ処理
	##--------------------------------------------------
	ave_list_round = data_treatment( ave_list, '評価値',2)
	chg_list_round = data_treatment( chg_list, '最安値',0)
	
	##--------------------------------------------------
	##-- ◆ 8 .  地域別データのリスト化
	##--------------------------------------------------
	data_list =[area_name,ave_list_round, chg_list_round]
	each_city_hotels .append(data_list)
	
##--------------------------------------------------
##-- ◆ 2 .  都市データ取得LOOP (終了)
##--------------------------------------------------

##--------------------------------------------------
##-- ◆ 9 . 地域別データのファイル出力
##--------------------------------------------------
pd.DataFrame(each_city_hotels,columns=['都市名','レビュー評価値','最安値']).to_csv('地域別の比較データ.csv',index=False,encoding='utf-8-sig')
pd.DataFrame(each_city_hotels,columns=['都市名','レビュー評価値','最安値'])

