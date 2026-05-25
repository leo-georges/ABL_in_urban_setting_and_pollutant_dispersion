# -*- coding: utf-8 -*-
"""
Created on Mon Feb 16 09:30:17 2026

@author: lgeorges2022
"""

"""
Script de post-traitement des simulations CFD CEDVAL_B1-1 sur Star-CCM+
"""

#%% import libraries

import numpy as np
import pandas as pd
import math
import matplotlib.pyplot as plt

from scipy.interpolate import griddata
import matplotlib.patches as patches

import os

os.chdir("C:/Users/leoge/OneDrive/Documents/Centrale Nantes/ei4/PROJET_PHYCITE/pp_corr")

#%% load test results and define parameters

U_ref=6.3 #m.s-1
H_ref=0.66 #m
H=0.125 #m
Uref_sim=6.3  #6.7

#%% Load all data

"""
This section loads all the experimental, simulation and Chen & Liu (2013) results'
THe STAR-CCM+ data is pre-processed for easier processing and plotting
"""

#### ---------- #### CEDVAL Wind Tunnel Test Restults #### ----------- ####
# Approaching flow
file = 'B1-1-AF.xlsx'
path_file=file
df_af=pd.read_excel(path_file,sheet_name='Sheet1',header=0)
df_af=df_af.sort_values(by='Z').set_index('Z')

df_af["TKE"]=0.5* (((((df_af["u"]*(df_af["u-turb"]/100))**2) 
                              +(df_af["v"]*(df_af["v-turb"]/100))**2)
                              +(df_af["w"]*(df_af["w-turb"]/100))**2) )/(U_ref**2)



#%%

####### Test Results
# Load Test results sheet
file = 'B1-1-TR.xlsx'
path_file=file #"\\data-pfe\lgeorges2022\PHYCITE\PROJET_PHYCITE\B1-1-TR.XLS"
df_tr=pd.read_excel(path_file,sheet_name='B1-1-TR_pp',header=0)

# positions of probes at (X=0.56; Y=0),(X=0.8; Y=0), (X=1.04; Y=0) and (X=0.56; Y=-1),(X=0.8; Y=-1), (X=1.04; Y=-1)
probe_X=[0.56,0.8,1.04]
probe_Y=[0,-1]
# Wind profile
df_tr_wp=df_tr[(df_tr['X']==0.56) & (df_tr['Y']==0)][['Z','u/Uref']].sort_values(by='Z').set_index('Z')
df_tr_wp.rename(columns={'u/Uref': 'X=0.56;Y=0'}, inplace=True)
for y in probe_Y:
    for x in probe_X:
        name_col= 'X='+str(x)+';Y='+str(y)
        df_tr_wp[name_col]=df_tr[(df_tr['X']==x) & (df_tr['Y']==y)][['Z','u/Uref']].sort_values(by='Z').set_index('Z')['u/Uref']

# TKE profile        
df_tr_tke=df_tr[(df_tr['X']==0.56) & (df_tr['Y']==0)][["Z","u","u-turb","v","v-turb","w","w-turb"]].sort_values(by='Z').set_index('Z')
df_tr_tke.rename(columns={"u":"u:X=0.56;Y=0","u-turb": "u-turb:X=0.56;Y=0","v":"v:X=0.56;Y=0","v-turb":"v-turb:X=0.56;Y=0","w":"w:X=0.56;Y=0","w-turb":"w-turb:X=0.56;Y=0"}, inplace=True)
df_tr_tke["X=0.56;Y=0"]=0.5* (((((df_tr_tke["u:X=0.56;Y=0"]*(df_tr_tke["u-turb:X=0.56;Y=0"]/100))**2) 
                              +(df_tr_tke["v:X=0.56;Y=0"]*(df_tr_tke["v-turb:X=0.56;Y=0"]/100))**2)
                              +(df_tr_tke["w:X=0.56;Y=0"]*(df_tr_tke["w-turb:X=0.56;Y=0"]/100))**2) )/(U_ref**2)
for y in probe_Y:
    for x in probe_X:
        col1,col2= "u:"+'X='+str(x)+';Y='+str(y), "u-turb:"+'X='+str(x)+';Y='+str(y)
        df_tr_tke[[col1,col2]]=df_tr[(df_tr['X']==x) & (df_tr['Y']==y)][['Z',"u","u-turb"]].sort_values(by='Z').set_index('Z')[["u","u-turb"]]
        col3,col4= "v:"+'X='+str(x)+';Y='+str(y), "v-turb:"+'X='+str(x)+';Y='+str(y)
        df_tr_tke[[col3,col4]]=df_tr[(df_tr['X']==x) & (df_tr['Y']==y)][['Z',"v","v-turb"]].sort_values(by='Z').set_index('Z')[["v","v-turb"]]
        col5,col6= "w:"+'X='+str(x)+';Y='+str(y), "w-turb:"+'X='+str(x)+';Y='+str(y)
        df_tr_tke[[col5,col6]]=df_tr[(df_tr['X']==x) & (df_tr['Y']==y)][['Z',"w","w-turb"]].sort_values(by='Z').set_index('Z')[["w","w-turb"]]
        name_col='X='+str(x)+';Y='+str(y)
        
        df_tr_tke[name_col]=0.5*(((((df_tr_tke[col1]*(df_tr_tke[col2]/100))**2) 
                                      +(df_tr_tke[col3]*(df_tr_tke[col4]/100))**2)
                                      +(df_tr_tke[col5]*(df_tr_tke[col6]/100))**2))/(U_ref**2)
        
        # df_tr_tke[name_col]=0.667*((df_tr_tke[col1]*(df_tr_tke[col2]/100))**2) /(U_ref**2)
                                      # +(df_tr_tke[col3]*(df_tr_tke[col4]/100))**2)
                                      # +(df_tr_tke[col5]*(df_tr_tke[col6]/100))**2))

#### --------- #### Chen and Liu 2013 #### ----------- ####
file = 'Chen_Liu_2013.xlsx'

path_file=file #"\\data-pfe\lgeorges2022\PHYCITE\PROJET_PHYCITE\B1-1-TR.XLS"
# Wind profiles
df_chen_wp=pd.read_excel(path_file,sheet_name='WP',header=0)
# TKE profile
df_chen_tke_sim=pd.read_excel(path_file,sheet_name='TKE_sim',header=0)
# K span
df_chen_K_sim=pd.read_excel(path_file,sheet_name='K_sim',header=0)


#### ----------- #### STAR-CCM+ #### ---------- ####
# Approaching flow
file = 'B1-1_starccm_af.csv'
path_file=file
df_sim_af=pd.read_csv('B1-1_starccm_af.csv')
df_sim_af['Z']=df_sim_af[df_sim_af.columns.values[0]]/H
df_sim_af=df_sim_af.set_index('Z')
df_sim_af = df_sim_af.drop(columns=df_sim_af.columns[df_sim_af.columns.str.contains('Position', case=False, regex=True)])
df_sim_af.columns = df_sim_af.columns.str.replace(": Velocity[i] (m/s)", "", regex=False)
df_sim_af['u/Uref']=df_sim_af['AF X=-11']/Uref_sim

file = 'B1-1_starccm_af_tke.csv'
path_file=file
df_sim_af_tke=pd.read_csv('B1-1_starccm_af_tke.csv')
df_sim_af_tke['Z']=df_sim_af_tke[df_sim_af_tke.columns.values[0]]/H
df_sim_af_tke=df_sim_af_tke.set_index('Z')
df_sim_af_tke = df_sim_af_tke.drop(columns=df_sim_af_tke.columns[df_sim_af_tke.columns.str.contains('Position', case=False, regex=True)])
df_sim_af_tke.columns = df_sim_af_tke.columns.str.replace(": Turbulent Kinetic Energy (J/kg)", "", regex=False)
df_sim_af_tke['TKE/U_ref^2']=df_sim_af_tke['AF X=-11']/(Uref_sim**2)

# Wind profile
df_sim_wp=pd.read_csv('B1-1_starccm_wp.csv')
df_sim_wp['Z']=df_sim_wp[df_sim_wp.columns.values[0]]/H
df_sim_wp=df_sim_wp.set_index('Z')
df_sim_wp = df_sim_wp.drop(columns=df_sim_wp.columns[df_sim_wp.columns.str.contains('Position', case=False, regex=True)])
df_sim_wp.columns = df_sim_wp.columns.str.replace(": Velocity[i] (m/s)", "", regex=False)
df_sim_wp=df_sim_wp/Uref_sim # make it dimensionless

# TKE Profile
df_sim_tke=pd.read_csv('B1-1_starccm_tke_profile.csv',sep=',')
df_sim_tke['Z']=df_sim_tke[df_sim_tke.columns.values[0]]/H
df_sim_tke=df_sim_tke.set_index('Z')
df_sim_tke = df_sim_tke.drop(columns=df_sim_tke.columns[df_sim_tke.columns.str.contains('Position', case=False, regex=True)])
df_sim_tke.columns = df_sim_tke.columns.str.replace(": Turbulent Kinetic Energy (J/kg)", "", regex=False)
# df_sim_tke = df_sim_tke.astype(float)
df_sim_tke= df_sim_tke/(Uref_sim**2) # make it dimensionless
df_sim_tke = df_sim_tke.sort_index(ascending=True)



#%% Plots

# Approaching Flow

plt.figure(figsize=(10*0.75,6*0.75))
plt.plot(df_af['u/Uref'],df_af.index.values,marker='o',label='CEDVAL B1-1 WT')

plt.plot(df_sim_af['u/Uref'],df_sim_af.index.values,marker='^',label='STAR-CCM+')
plt.legend()
plt.title('Approaching flow')
plt.ylabel('Z (H)')
plt.xlabel('u/Uref')

plt.grid()

plt.savefig('plots/AF_profile.png')
plt.show()

## AF TKE

plt.figure(figsize=(10*0.75,6*0.75))

plt.plot(df_af['TKE'],df_af.index.values,marker='o',label='CEDVAL B1-1 WT')

plt.plot(df_sim_af_tke['TKE/U_ref^2'],df_sim_af_tke.index.values,marker='^',label='STAR-CCM+')
plt.legend()
plt.title('Approaching flow TKE')
plt.ylabel('Z (z/H)')
plt.xlabel('$TKE/U_{ref}^2$')

plt.grid()

plt.savefig('plots/AF_tke_profile.png')
plt.show()




# Wind profiles
df=df_sim_wp
fig , axes = plt.subplots(ncols=3, nrows=2,sharex=True,sharey=True,
                         figsize=(12*0.75,8*0.75))
axes=axes.flatten()
i=0
for y in probe_Y:
    for x in probe_X:
        axi=axes[i]
        name_col= 'X='+str(x)+';Y='+str(y)
        axi.plot(df_tr_wp[name_col],df_tr_wp.index.values,marker='o',linestyle='',label='CEDVAL B1-1 WT')
        axi.plot(df[name_col],df.index.values,marker='^',linestyle='-',label='Star-CCM+')
        axi.plot(df_chen_wp[name_col],df_chen_wp['Z '+name_col],
                 marker='^',mfc='None',
                 linestyle='',
                 label='Chen et al. (2013)')
        axi.set_title(name_col)
        axes[0].legend()
        axi.set_xlim(-0.2,1)
        axi.set_ylim(0,2)
        axi.grid()
        i=i+1
fig.suptitle('$U/U_{ref}$')
fig.supxlabel('$U/U_{ref}$')
fig.supylabel('$Z$ $(z/H)$')
plt.tight_layout()

plt.savefig('plots/wind_profile.png')
plt.show()
        
        
# TKE profiles
df=df_sim_tke
fig , axes = plt.subplots(ncols=3, nrows=2,sharex=True,sharey=True,
                         figsize=(12*0.75,8*0.75))
axes=axes.flatten()

i=0
for y in probe_Y:
    for x in probe_X:
        axi=axes[i]
        name_col='X='+str(x)+';Y='+str(y)
        # axi.plot(df_chen_tke_meas[name_col]/(U_ref**2),df_chen_tke_meas['Z '+name_col],
        #          marker='o',
        #          linestyle='-',
        #          label='CEDVAL B1-1 WT')
        if i==0:
            arr=np.append(df_tr_tke[['X=0.56;Y=0']][:-4].values,df_tr_tke[['X=0.56;Y=0']][-2:].values)
            ind=np.append(df_tr_tke.index.values[:-4],df_tr_tke.index.values[-2:])
            axi.plot(arr,ind,
                     marker='o',#mfc='None',
                     linestyle='-',
                     label='CEDVAL B1-1 WT')
                
        else:
            axi.plot(df_tr_tke[name_col],df_tr_tke.index.values,
                 marker='o',#mfc='None',
                 linestyle='-',
                 label='CEDVAL B1-1 WT')
        # axes[i].plot(df_tr_tke1[name_col],df_tr_tke1.index.values,
        #          marker='o',label='CEDVAL B1-1 WT')
        axi.plot(df[name_col],df.index.values,
                 marker='^',linestyle='-',label='Star-CCM+')
        # axi.plot(df_chen_tke_meas[name_col]/(U_ref**2),df_chen_tke_meas['Z '+name_col],
        #          marker='o',mfc='None',
        #          linestyle='',
        #          label='Chen et al. (2013) meas.')
        axi.plot(df_chen_tke_sim[name_col]/(U_ref**2),df_chen_tke_sim['Z '+name_col],
                 marker='^',mfc='None',
                 linestyle='',
                 label='Chen et al. (2013)')
        # axes[i].plot(df_tr_tke1[name_col],df_tr_tke1.index.values,
        #           marker='o',mfc='None',linestyle='None', #label= r'$\frac{\sin(x)}{x}$'
        #           label=r"$\frac{1}{U_{ref}^2}\frac{ (u'v')^2+(u'w')^2 }{0.3}$"
        #           )
        axi.set_title(name_col)
        # if i in {0,3}:
        #     axi.set_ylabel('Z (z/H)')
        # if i>2:
        #     axi.set_xlabel('$TKE/U_{ref}^2$')
        axes[0].legend()
        axi.set_xlim(0,0.03)
        axi.set_ylim(0,2)
        axi.grid()
        i=i+1
fig.suptitle('$TKE/U_{ref}^2$ vertical profiles',size=16)
fig.supxlabel('$TKE/U_{ref}^2$')
fig.supylabel('$Z$ $(z/H)$')
plt.tight_layout()

plt.savefig('plots/TKE_profile.png')
plt.show()


#%% functions geometrical biais dispersion
seuil=1

def fractional_bias(obs, pred):
    ix=np.where(np.abs(obs)>seuil)
    obs=obs[ix]
    pred=pred[ix]
    N=len(obs)
    s_obs=np.sum(obs)
    s_pred=np.sum(pred)
    FB=2*((1/N)*s_obs - (1/N)*s_pred)/((1/N)*s_obs + (1/N)*s_pred)
    return FB

def mean_geometric_bias(obs, pred):
    obs = np.asarray(obs, dtype=float)
    pred = np.asarray(pred, dtype=float)
    ix=np.where(np.abs(obs)>seuil)
    obs=obs[ix]
    pred=pred[ix]
    N=len(obs)
    s_obs=np.sum(np.log(obs))
    s_pred=np.sum(np.log(pred))
    MG=np.exp((1/N)*s_obs - (1/N)*s_pred)
    return MG

def variance_geometric(obs, pred):
    obs = np.asarray(obs, dtype=float)
    pred = np.asarray(pred, dtype=float)
    ix=np.where(np.abs(obs)>seuil)
    obs=obs[ix]
    pred=pred[ix]
    N=len(obs)
    l_obs=np.log(obs)
    l_pred=np.log(pred)
    s=np.sum((l_obs-l_pred)**2)
    VG=np.exp(1/N * s)
    return VG

def fac2(obs,pred):
    ix=np.where(np.abs(obs)>seuil)
    obs=obs[ix]
    pred=pred[ix]
    N=len(obs)
    ratio=pred/obs
    n=ratio
    for i in range(len(ratio)):
        if ratio[i]>=1/2 and ratio[i]<2:
            n[i]=1
        else :
            n[i]=0
    f2=1/N * np.sum(n)
    return f2

#%% Pollutant dispersion

# K span wise at (X=0.52;Z=0.06), ....
probe_X=[0.52,0.6,0.76,0.92,1.08,1.16,1.20,1.28,1.36,1.44]
probe_Z=0.06

df_tr_K=df_tr[(df_tr['X']==0.52) & (df_tr['Z']==0.06)][['Y','K']].sort_values(by='Y').set_index('Y')
df_tr_K.rename(columns={'K':'X=0.52;Z=0.06'}, inplace=True)

for x in probe_X:
    name_col= f'X={x:.2f};Z={probe_Z:.2f}'
    df_tr_K[name_col]=(df_tr[(df_tr['X']==x) & (df_tr['Z']==probe_Z)][['Y','K']].sort_values(by='Y').set_index('Y'))['K']


#%%  Load K span 
# load simulation K
df_sim_K=pd.read_csv("B1-1_starccm_K.csv")

probe_X=[0.52,0.60,0.76,0.92,1.08,1.16,1.20,1.28,1.36,1.44]
probe_Z=0.06

# df=df_sim_K[[name_col+': Position[Y] (m)',name_col+': Pollutant']].sort_values(by=name_col+': Position[Y] (m)',ascending=True)[[name_col+': Position[Y] (m)',name_col+': Pollutant']]
for x in probe_X:
    name_col= f"X={x:.2f};Z={probe_Z:.2f}"
    subset=df_sim_K[[name_col+': Position[Y] (m)',name_col+': Pollutant']].sort_values(by=name_col+': Position[Y] (m)')[name_col+': Pollutant'].values
    df_sim_K[name_col] = subset

subset=df_sim_K[[name_col+': Position[Y] (m)',name_col+': Pollutant']].sort_values(by=name_col+': Position[Y] (m)')[name_col+': Position[Y] (m)'].values
df_sim_K['Y'] = subset/H
df_sim_K = df_sim_K.drop(columns=df_sim_K.columns[df_sim_K.columns.str.contains('Position', case=False, regex=True)])
df_sim_K = df_sim_K.drop(columns=df_sim_K.columns[df_sim_K.columns.str.contains('Pollutant', case=False, regex=True)])
# df_sim_K.columns = df_sim_K.columns.str.replace(": Pollutant", "", regex=False)
df_sim_K=df_sim_K.set_index('Y')

S_source=4* (0.056*H*0.136*H) #(0.0122*0.011)#
C_source=1000*4*(0.056*H*0.136*H)#*(0.0976*H*0.088*H)#
v_source=1
Q_source=1#v_source*S_source
df_sim_K=(df_sim_K/(C_source*Uref_sim*H**2))*Q_source

#%% Plot K span

#### between 2 obstacle behind source building
fig , axes = plt.subplots(ncols=3, nrows=2,sharex=True,
                          # sharey=True,
                         figsize=(12*0.75,8*0.75))
axes=axes.flatten()
df=df_sim_K
res_exp=np.array([])
res_sim=np.array([])
i=0
probe_X=[0.52,0.60,0.76,0.92,1.08,1.16]
for x in probe_X:
    axi=axes[i]     
    name_col=f'X={x:.2f};Z=0.06'
    axes[i].plot(df_tr_K.index.values,df_tr_K[name_col],
              marker='o',linestyle='-',label='CEDVAL B1-1')
    axi.plot(df.index.values,df[name_col],
              marker='^',linestyle='-',label='Star-CCM+')
    
    axi.plot(df_chen_K_sim['Y '+name_col],df_chen_K_sim[name_col],
              marker='^',mfc='None',
              linestyle='',
              label='Chen et al. (2013)')
    axi.set_title(name_col)
    
    # axi.axvspan(-0.06475/H,-0.04775/H,color='grey',alpha=0.3)
    # axi.axvspan(-0.02725/H, -0.01025/H,color='grey',alpha=0.3)
       
    axi.fill_between([-0.06475/H,-0.04775/H],y1=0,y2=(Uref_sim*H**2)/(Q_source*S_source),color='yellow',alpha=0.3)
    axi.fill_between([-0.02725/H, -0.01025/H],y1=0,y2=(Uref_sim*H**2)/(Q_source*S_source),color='yellow',alpha=0.3)
    
    
    
    obs=df_tr_K[name_col].values
    pred=df.loc[-1.44:0][name_col].values
    
    res_exp=np.append(res_exp,obs)
    res_sim=np.append(res_sim,pred)

    FB=fractional_bias(obs, pred)
    MG=mean_geometric_bias(obs, pred)   
    VG=variance_geometric(obs, pred)    
    f2=fac2(obs, pred)    
    handles = [patches.Rectangle((0, 0), 1, 1, fc="white", ec="white",
                                lw=0, alpha=0)] * 10
    # create the corresponding number of labels (= the text you want to display)
    labels = []#"R-squared: {r2}"
    labels.append('$FB$ = {0:.4g}'.format(FB) )
    labels.append('$MG$ = {0:.4g}'.format(MG) )
    labels.append('$VG$ = {0:.4g}'.format(VG) )
    labels.append('$Fac2$ = {0:.4g}'.format(f2) )

    # create the legend, supressing the blank space of the empty line symbol and the
    # padding between symbol and label by setting handlelenght and handletextpad
    
    stats_text = "\n".join(labels)

    # 2. Add the text to the plot
    # (0.05, 0.95) places it in the top-left corner
    # transform=axi.transAxes ensures coordinates are 0 to 1 relative to the plot box
    if i==0:
        axi.text(0.025, 0.65, stats_text, 
             transform=axi.transAxes, 
             fontsize='small', 
             verticalalignment='top', 
             bbox=dict(boxstyle='round',
                       facecolor='white', alpha=0.7, 
                       edgecolor='lightgrey'))
        # axi.scatter(0.9, 0.9, marker=r'$\odot$', s=500, color='k', transform=axi.transAxes)
        # # Add text next to it
        # axi.text(0.80, 0.80, 'Flow Direction', 
        #       transform=axi.transAxes, verticalalignment='center',
        #       size=8)

        axi.legend(loc='upper left',fontsize='small')
    else :     
        axi.text(0.025, 0.98, stats_text, 
             transform=axi.transAxes, 
             fontsize='small', 
             verticalalignment='top', 
             bbox=dict(boxstyle='round', facecolor='white', alpha=0.7, edgecolor='lightgrey'))
    # axi.legend(handles, labels, loc='best', fontsize='small',
            # fancybox=True, framealpha=0.7,
            # handlelength=0, handletextpad=0)

    axi.set_xlim(-1.5,0)#1.5)
    born_y=np.array([250,75,50,50,50,50])
    born_x=np.array([-10,-3,-2,-2,-2,-2])

    axi.set_ylim(born_x[i],born_y[i])
    axi.grid()
    i=i+1
    
fig.suptitle("Adim. pollutant concentration $K$",size=16)
fig.supxlabel("$Y$ $(y/H)$")
fig.supylabel("$K$")
plt.tight_layout()

plt.savefig('plots/pollutant_dispersion_span.png')
plt.show()

FB=fractional_bias(res_exp, res_sim)
MG=mean_geometric_bias(res_exp, res_sim)   
VG=variance_geometric(res_exp, res_sim)   
f2=fac2(res_exp, res_sim)  
print(FB,MG,VG,f2)

#### in the street canyon ####

fig , axes = plt.subplots(ncols=2, nrows=2,sharex=True,
                          # sharey=True,
                         figsize=(12*0.75,8*0.75))
axes=axes.flatten()
df=df_sim_K

i=0
probe_X=[1.20,1.28,1.36,1.44]
for x in probe_X:
    axi=axes[i]     
    name_col=f'X={x:.2f};Z=0.06'
    axes[i].plot(df_tr_K.index.values,df_tr_K[name_col],
              marker='o',linestyle='-',label='CEDVAL B1-1')
    axi.plot(df.loc[-1.4:-0.6].index.values,df[name_col].loc[-1.4:-0.6],
              marker='^',linestyle='-',label='Star-CCM+')
    # axi.plot(df.index.values,df[name_col],
    #           marker='^',linestyle='-',label='Star-CCM+')
    
    # axi.plot(df_chen_K_sim['Y '+name_col],df_chen_K_sim[name_col],
    #           marker='^',mfc='None',
    #           linestyle='',
    #           label='Chen et al. (2013)')
    axi.set_title(name_col)
    
    axi.axvspan(-0.6,0.6,color='grey',alpha=1.0)
    axi.axvspan(-2.2, -1.4,color='grey',alpha=1)
       
    # axi.fill_between([-0.06475/H,-0.04775/H],y1=0,y2=2.5,color='grey',alpha=0.3)
    # axi.fill_between([-0.02725/H, -0.01025/H],y1=0,y2=2.5,color='grey',alpha=0.3)
    
    
    
    obs=df_tr_K[name_col].values
    pred=df.loc[-1.44:0][name_col].values

    FB=fractional_bias(obs, pred)
    MG=mean_geometric_bias(obs, pred)   
    VG=variance_geometric(obs, pred)    
    f2=fac2(obs, pred)    
    handles = [patches.Rectangle((0, 0), 1, 1, fc="white", ec="white",
                                lw=0, alpha=0)] * 10
    # create the corresponding number of labels (= the text you want to display)
    labels = []#"R-squared: {r2}"
    labels.append('$FB$ = {0:.4g}'.format(FB) )
    labels.append('$MG$ = {0:.4g}'.format(MG) )
    labels.append('$VG$ = {0:.4g}'.format(VG) )
    labels.append('$Fac2$ = {0:.4g}'.format(f2) )

    # create the legend, supressing the blank space of the empty line symbol and the
    # padding between symbol and label by setting handlelenght and handletextpad
    
    stats_text = "\n".join(labels)

    # 2. Add the text to the plot
    # (0.05, 0.95) places it in the top-left corner
    # transform=axi.transAxes ensures coordinates are 0 to 1 relative to the plot box
     
    if i==0:
        axi.text(0.02, 0.7, stats_text, 
             transform=axi.transAxes, 
             fontsize='small', 
             verticalalignment='top', 
             bbox=dict(boxstyle='round', facecolor='white', alpha=0.7, edgecolor='lightgrey'))
        axi.legend(loc='upper left',fontsize='small')
        # axi.scatter(0.9, 0.9, marker=r'$\odot$', s=500, color='k', transform=axi.transAxes)
        # # Add text next to it
        # axi.text(0.82, 0.82, 'Flow Direction', 
        #       transform=axi.transAxes, verticalalignment='center',
        #       size=8)
    else :     
        axi.text(0.02, 0.98, stats_text, 
             transform=axi.transAxes, 
             fontsize='small', 
             verticalalignment='top', 
             bbox=dict(boxstyle='round', facecolor='white', alpha=0.7, edgecolor='lightgrey'))
 
    
    axi.set_xlim(-1.5,0)#1.5)
    axi.set_ylim(-0.1,6)
    axi.grid()
    i=i+1
    

fig.suptitle("Adim. pollutant concentration $K$",size=16)
fig.supxlabel("$Y$ $(y/H)$")
fig.supylabel("$K$")
plt.tight_layout()


plt.savefig('plots/pollutant_dispersion_span_canyon.png')

plt.show()



#%% K plume in plane XY Z=0.06H
# 1. Load the new data

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import griddata
import matplotlib.patches as patches
from matplotlib.colors import LogNorm # For better visibility of low concentrations

# 1. Load data
df = pd.read_csv('B1-1_starccm_pollutant_plane_Z0_05.csv')

# Ensure we are on a single horizontal slice
# Based on your image, Z is constant at 0.0075


x_raw = df['X (m)']/H
y_raw = df['Y (m)']/H
c_raw = (df['Pollutant']/(C_source*Uref_sim*H**2))/Q_source

# 2. Create Grid
res = 400
xi = np.linspace(x_raw.min(), x_raw.max(), res)
yi = np.linspace(y_raw.min(), y_raw.max(), res)
X, Y = np.meshgrid(xi, yi)

# 3. Interpolate Concentration
# Cubic is smoother for dispersion plumes
C = griddata((x_raw, y_raw), c_raw, (X, Y), method='cubic')

# 4. Plotting
fig, ax = plt.subplots(figsize=(12*0.75, 8*0.75))

# Use contourf for filled color regions
# If data range is huge, use norm=LogNorm() inside contourf
levels = np.linspace(0, 40, 19)
cp = ax.contourf(X, Y, C, levels=levels, cmap='YlOrRd', extend='both')


# cb = ax.set_colorbar(cp, ticks=np.linspace(0,50,11))
# cb.set_label('Pollutant Concentration')

# 5. Overlay Buildings (Grey Boxes)
# Adjust these coordinates to your actual building layout
x_centers = np.array([-6.4,	-4.8,	-3.2,	-1.6,	-0,	1.6, 3.2])
y_centers = [-2, 0, 2]
b_width, b_height = 0.8, 1.2
for yc in y_centers:
    for xc in x_centers:
        rect = patches.Rectangle((xc - b_width/2, yc - b_height/2), 
                                 b_width, b_height, 
                                 facecolor='lightgrey', edgecolor='grey', zorder=5)
        ax.add_patch(rect)


# 6. Final Formatting
cb = plt.colorbar(cp)
levels = np.linspace(0, 40, 9)
cb.set_ticks(levels)
cb.set_label('K')
ax.set_aspect('equal')
ax.set_xlabel('x (H)')
ax.set_ylabel('y (H)')
ax.set_xlim(-1,3)
ax.set_ylim(-2,2)
ax.set_title('Pollutant Dispersion in XY Plane (Z=0.06)')
plt.tight_layout()
plt.savefig('plots/pollutant_dispersion_plane_xy_Z_0_06.png')
plt.show()

###### plan XZ Y=0

# 1. Load data
df = pd.read_csv('B1-1_starccm_pollutant_plane_Y_0.csv')

# Ensure we are on a single horizontal slice
# Based on your image, Z is constant at 0.0075


x_raw = df['X (m)']/H
y_raw = df['Z (m)']/H
c_raw = (df['Pollutant']/(C_source*Uref_sim*H**2))/Q_source

# 2. Create Grid
res = 400
xi = np.linspace(x_raw.min(), x_raw.max(), res)
yi = np.linspace(y_raw.min(), y_raw.max(), res)
X, Y = np.meshgrid(xi, yi)

# 3. Interpolate Concentration
# Cubic is smoother for dispersion plumes
C = griddata((x_raw, y_raw), c_raw, (X, Y), method='cubic')

# 4. Plotting
fig, ax = plt.subplots(figsize=(15*0.75, 5*0.75))

# Use contourf for filled color regions
# If data range is huge, use norm=LogNorm() inside contourf
levels = np.linspace(0, 40, 19)
cp = ax.contourf(X, Y, C, levels=levels, cmap='YlOrRd', extend='both')


# cb = ax.set_colorbar(cp, ticks=np.linspace(0,50,11))
# cb.set_label('Pollutant Concentration')

# 5. Overlay Buildings (Grey Boxes)
# Adjust these coordinates to your actual building layout

buildings_xz = [
    [-6.8, 0, 0.8, 1.0], 
    [-5.2, 0, 0.8, 1.0],
    [-3.6, 0, 0.8, 1.0],
    [-2.0, 0, 0.8, 1.0],
    [ -0.4, 0, 0.8, 1.0],
    [ 1.2, 0, 0.8, 1.0],
    [ 2.8, 0, 0.8, 1.0]
]
for b in buildings_xz:
    rect = patches.Rectangle((b[0], b[1]), b[2], b[3], 
                             linewidth=1, 
                             edgecolor='grey', 
                             facecolor='lightgrey', 
                             zorder=5) # zorder=5 ensures they sit ON TOP of streamlines
    ax.add_patch(rect)

# 6. Final Formatting
cb = plt.colorbar(cp)
levels = np.linspace(0, 40, 9)
cb.set_ticks(levels)
cb.set_label('K')
ax.set_aspect('equal')
ax.set_xlabel('X (x/H)')
ax.set_ylabel('Z (z/H)')
ax.set_xlim(-1,3)
ax.set_ylim(0,1.5)
ax.set_title('Pollutant Dispersion in XZ Plane (Y=0)')
plt.tight_layout()
plt.savefig('plots/pollutant_dispersion_plane_xz_Y_0.png')
plt.show()


#%% Velocity plane XZ X=0 + Zoom

from scipy.interpolate import griddata
import matplotlib.patches as patches

buildings_xz = [
    [-6.8, 0, 0.8, 1.0], 
    [-5.2, 0, 0.8, 1.0],
    [-3.6, 0, 0.8, 1.0],
    [-2.0, 0, 0.8, 1.0],
    [ -0.4, 0, 0.8, 1.0],
    [ 1.2, 0, 0.8, 1.0],
    [ 2.8, 0, 0.8, 1.0]
]

# 1. Load your file (replace with your actual filename)
# B1-1_starccm_velocity_vector_plane_xz
# df = pd.read_csv('B1-1_starccm_velocity_vector_symm_plane.csv')
df = pd.read_csv('B1-1_starccm_velocity_vector_plane_xz.csv')


df_filtered = df[(df.iloc[:, 4] >= 0) & (df.iloc[:, 4] <= 2)]

# Extract coordinates and velocity components from filtered data
x_raw = df_filtered.iloc[:, 2]/H  # X column
z_raw = df_filtered.iloc[:, 4]/H  # Z column
u_raw = df_filtered.iloc[:, 0]  # Velocity[i]
w_raw = df_filtered.iloc[:, 1]  # Velocity[k]

# 3. Define a structured grid based on the filtered range
res_x,res_z = 600,300 
xi = np.linspace(x_raw.min(), x_raw.max(), res_x)
zi = np.linspace(0, 2, res_z) # Explicitly set grid to [0, 2]
X, Z = np.meshgrid(xi, zi)

# 4. Interpolate (linear is usually best for CFD data)
U = griddata((x_raw, z_raw), u_raw, (X, Z), method='linear')
W = griddata((x_raw, z_raw), w_raw, (X, Z), method='linear')

# Calculate magnitude for color mapping
mag = np.sqrt(U**2 + W**2)

# 5. Create the Plot
plt.figure(figsize=(15*0.75, 5*0.75))

# Use streamplot with the filtered range
strm = plt.streamplot(X, Z, U, W, color=mag, cmap='turbo', 
                      density=3, linewidth=1.2, arrowsize=1.2)

# Styling to match your reference
plt.colorbar(strm.lines, label='Velocity Magnitude (m/s)')
plt.xlabel('X (x/H)')
plt.ylabel('Z (z/H)')
plt.ylim(0, 2.0) # Force axis limits
plt.xlim(-10,10)
plt.title('Streamlines (XZ Plane Y=0)')
plt.grid(True, linestyle='--', alpha=0.5)

plt.tight_layout()

# 1. Define your building coordinates: [x_start, z_start, width, height]
# Looking at your image, they seem to be between x = -7 and x = 4


# 2. Get the current axis
ax = plt.gca()

# 3. Add each rectangle to the plot
buildings_xz = [
    [-6.8, 0, 0.8, 1.0], 
    [-5.2, 0, 0.8, 1.0],
    [-3.6, 0, 0.8, 1.0],
    [-2.0, 0, 0.8, 1.0],
    [ -0.4, 0, 0.8, 1.0],
    [ 1.2, 0, 0.8, 1.0],
    [ 2.8, 0, 0.8, 1.0]
]
for b in buildings_xz:
    rect = patches.Rectangle((b[0], b[1]), b[2], b[3], 
                             linewidth=1, 
                             edgecolor='grey', 
                             facecolor='lightgrey', 
                             zorder=5) # zorder=5 ensures they sit ON TOP of streamlines
    ax.add_patch(rect)
plt.savefig('plots/streamlines_plane_xz_X_0.png')

plt.show()

## 
res = 300 
xi = np.linspace(-1, 4, res)
zi = np.linspace(0, 2, res) # Explicitly set grid to [0, 2]
X, Z = np.meshgrid(xi, zi)

# 4. Interpolate (linear is usually best for CFD data)
U = griddata((x_raw, z_raw), u_raw, (X, Z), method='linear')
W = griddata((x_raw, z_raw), w_raw, (X, Z), method='linear')

# Calculate magnitude for color mapping
mag = np.sqrt(U**2 + W**2)


plt.figure(figsize=(15*0.75, 5*0.75))

# Use streamplot with the filtered range
strm = plt.streamplot(X, Z, U, W, color=mag, cmap='turbo', 
                      density=2, linewidth=1.2, arrowsize=1.2)

# Styling to match your reference
plt.colorbar(strm.lines, label='Velocity Magnitude (m/s)')
plt.xlabel('X (x/H)')
plt.ylabel('Z (z/H)')
plt.ylim(0, 1.5) # Force axis limits
plt.xlim(-1,3)
plt.title('Streamlines (XZ Plane Y=0)')
plt.grid(True, linestyle='--', alpha=0.5)


# 1. Define your building coordinates: [x_start, z_start, width, height]
# Looking at your image, they seem to be between x = -7 and x = 4


# 2. Get the current axis
ax = plt.gca()

# 3. Add each rectangle to the plot
for b in buildings_xz:
    rect = patches.Rectangle((b[0], b[1]), b[2], b[3], 
                             linewidth=1, 
                             edgecolor='grey', 
                             facecolor='lightgrey', 
                             zorder=5) # zorder=5 ensures they sit ON TOP of streamlines
    ax.add_patch(rect)
plt.tight_layout()

plt.savefig('plots/streamlines_plane_xz_X_0_zoom.png')

plt.show()


#%% Velocity plan XY Z=0.5H + Zoom 


# 1. Load the new data
# Ensure your CSV columns match: Velocity[i], Velocity[j], X (m), Y (m)
df = pd.read_csv('B1-1_starccm_velocity_vector_plane_Z0_5.csv')

x_raw = df['X (m)']/H
y_raw = df['Y (m)']/H
u_raw = df['Velocity[i] (m/s)']
v_raw = df['Velocity[j] (m/s)']

# 2. Create a structured grid for interpolation
# Increase resolution for smoother lines in the wake regions
res_x, res_y = 500, 500
xi = np.linspace(x_raw.min(), x_raw.max(), res_x)
yi = np.linspace(y_raw.min(), y_raw.max(), res_y)
X, Y = np.meshgrid(xi, yi)

# Interpolate onto the grid
U = griddata((x_raw, y_raw), u_raw, (X, Y), method='cubic')
V = griddata((x_raw, y_raw), v_raw, (X, Y), method='cubic')
mag = np.sqrt(U**2 + V**2)

# 3. Plotting
fig, ax = plt.subplots(figsize=(15*0.75, 5*0.75))

# Streamlines - density=2.0 helps capture the recirculations between buildings
strm = ax.streamplot(X, Y, U, V, color=mag, cmap='turbo', 
                     density=3.0, linewidth=1, arrowsize=1.2)

# 4. Adding the Building Array (Matching image 855364)
# You have 3 rows and 7 columns of buildings in your reference
# Adjust these coordinates to match your actual building dimensions
x_centers = np.array([-6.4,	-4.8,	-3.2,	-1.6,	0,	1.6, 3.2])
y_centers = [-2, 0, 2]
b_width, b_height = 0.8, 1.2

for yc in y_centers:
    for xc in x_centers:
        rect = patches.Rectangle((xc - b_width/2, yc - b_height/2), 
                                 b_width, b_height, 
                                 facecolor='lightgrey', edgecolor='grey', zorder=5)
        ax.add_patch(rect)

# 5. Styling
plt.colorbar(strm.lines, label='Velocity Magnitude (m/s)')
ax.set_xlabel('X (x/H)')
ax.set_ylabel('Y (y/H)')
ax.set_xlim(-10,10)
ax.set_ylim(-4,4)
ax.set_title('Streamlines (XY Plane Z=0.5)')
ax.set_aspect('equal') # Critical for top-down views to avoid distortion
plt.grid(True, alpha=0.3, linestyle='--')
plt.tight_layout()


plt.savefig('plots/streamlines_plane_xy_Z_0_5.png')
plt.show()



df = pd.read_csv('B1-1_starccm_velocity_vector_plane_Z0_5.csv')

x_raw = df['X (m)']/H
y_raw = df['Y (m)']/H
u_raw = df['Velocity[i] (m/s)']
v_raw = df['Velocity[j] (m/s)']

res_x, res_y = 500, 500
xi = np.linspace(-1, 4, res_x)
yi = np.linspace(-2, 2, res_y)
X, Y = np.meshgrid(xi, yi)

# Interpolate onto the grid
U = griddata((x_raw, y_raw), u_raw, (X, Y), method='cubic')
V = griddata((x_raw, y_raw), v_raw, (X, Y), method='cubic')
mag = np.sqrt(U**2 + V**2)

# 3. Plotting
fig, ax = plt.subplots(figsize=(12*0.75, 8*0.75))

# Streamlines - density=2.0 helps capture the recirculations between buildings
strm = ax.streamplot(X, Y, U, V, color=mag, cmap='turbo', 
                     density=3.0, linewidth=1, arrowsize=1.2)

# 4. Adding the Building Array (Matching image 855364)
# You have 3 rows and 7 columns of buildings in your reference
# Adjust these coordinates to match your actual building dimensions
x_centers = np.array([-6.4,	-4.8,	-3.2,	-1.6,	0,	1.6, 3.2])
y_centers = [-2, 0, 2]
b_width, b_height = 0.8, 1.2

for yc in y_centers:
    for xc in x_centers:
        rect = patches.Rectangle((xc - b_width/2, yc - b_height/2), 
                                 b_width, b_height, 
                                 facecolor='lightgrey', edgecolor='grey', zorder=5)
        ax.add_patch(rect)

# 5. Styling
plt.colorbar(strm.lines, label='Velocity Magnitude (m/s)')
ax.set_xlabel('X (x/H)')
ax.set_ylabel('Y (y/H)')
ax.set_xlim(-1,3)
ax.set_ylim(-2,2)
ax.set_title('Streamlines (XY Plane Z=0.5)')
ax.set_aspect('equal') # Critical for top-down views to avoid distortion
plt.grid(True, alpha=0.3, linestyle='--')

plt.savefig('plots/streamlines_plane_xy_Z_0_5_zoom.png')
plt.show()


#%% Velocity plan XY Z=0.06H + Zoom 


# 1. Load the new data
# Ensure your CSV columns match: Velocity[i], Velocity[j], X (m), Y (m)
df = pd.read_csv('B1-1_starccm_velocity_plane_Z0_06.csv')

x_raw = df['X (m)']/H
y_raw = df['Y (m)']/H
u_raw = df['Velocity[i] (m/s)']
v_raw = df['Velocity[j] (m/s)']

# 2. Create a structured grid for interpolation
# Increase resolution for smoother lines in the wake regions
res_x, res_y = 500, 500
xi = np.linspace(x_raw.min(), x_raw.max(), res_x)
yi = np.linspace(y_raw.min(), y_raw.max(), res_y)
X, Y = np.meshgrid(xi, yi)

# Interpolate onto the grid
U = griddata((x_raw, y_raw), u_raw, (X, Y), method='cubic')
V = griddata((x_raw, y_raw), v_raw, (X, Y), method='cubic')
mag = np.sqrt(U**2 + V**2)

# 3. Plotting
fig, ax = plt.subplots(figsize=(15*0.75, 5*0.75))

# Streamlines - density=2.0 helps capture the recirculations between buildings
strm = ax.streamplot(X, Y, U, V, color=mag, cmap='turbo', 
                     density=3.0, linewidth=1, arrowsize=1.2)

# 4. Adding the Building Array (Matching image 855364)
# You have 3 rows and 7 columns of buildings in your reference
# Adjust these coordinates to match your actual building dimensions
x_centers = np.array([-6.4,	-4.8,	-3.2,	-1.6,	0,	1.6, 3.2])
y_centers = [-2, 0, 2]
b_width, b_height = 0.8, 1.2

for yc in y_centers:
    for xc in x_centers:
        rect = patches.Rectangle((xc - b_width/2, yc - b_height/2), 
                                 b_width, b_height, 
                                 facecolor='lightgrey', edgecolor='grey', zorder=5)
        ax.add_patch(rect)

# 5. Styling
plt.colorbar(strm.lines, label='Velocity Magnitude (m/s)')
ax.set_xlabel('X (x/H)')
ax.set_ylabel('Y (y/H)')
ax.set_xlim(-10,10)
ax.set_ylim(-4,4)
ax.set_title('Streamlines (XY Plane Z=0.06)')
ax.set_aspect('equal') # Critical for top-down views to avoid distortion
plt.grid(True, alpha=0.3, linestyle='--')


plt.savefig('plots/streamlines_plane_xy_Z_0_06.png')
plt.show()



df = pd.read_csv('B1-1_starccm_velocity_plane_Z0_06.csv')

x_raw = df['X (m)']/H
y_raw = df['Y (m)']/H
u_raw = df['Velocity[i] (m/s)']
v_raw = df['Velocity[j] (m/s)']

res_x, res_y = 500, 500
xi = np.linspace(-1, 4, res_x)
yi = np.linspace(-2, 2, res_y)
X, Y = np.meshgrid(xi, yi)

# Interpolate onto the grid
U = griddata((x_raw, y_raw), u_raw, (X, Y), method='cubic')
V = griddata((x_raw, y_raw), v_raw, (X, Y), method='cubic')
mag = np.sqrt(U**2 + V**2)

# 3. Plotting
fig, ax = plt.subplots(figsize=(12*0.75, 8*0.75))

# Streamlines - density=2.0 helps capture the recirculations between buildings
strm = ax.streamplot(X, Y, U, V, color=mag, cmap='turbo', 
                     density=3.0, linewidth=1, arrowsize=1.2)

# 4. Adding the Building Array (Matching image 855364)
# You have 3 rows and 7 columns of buildings in your reference
# Adjust these coordinates to match your actual building dimensions
x_centers = np.array([-6.4,	-4.8,	-3.2,	-1.6,	0,	1.6, 3.2])
y_centers = [-2, 0, 2]
b_width, b_height = 0.8, 1.2

for yc in y_centers:
    for xc in x_centers:
        rect = patches.Rectangle((xc - b_width/2, yc - b_height/2), 
                                 b_width, b_height, 
                                 facecolor='lightgrey', edgecolor='grey', zorder=5)
        ax.add_patch(rect)

# 5. Styling
plt.colorbar(strm.lines, label='Velocity Magnitude (m/s)')
ax.set_xlabel('X (x/H)')
ax.set_ylabel('Y (y/H)')
ax.set_xlim(-1,3)
ax.set_ylim(-2,2)
ax.set_title('Streamlines (XY Plane Z=0.06)')
ax.set_aspect('equal') # Critical for top-down views to avoid distortion
plt.grid(True, alpha=0.3, linestyle='--')
plt.tight_layout()

plt.savefig('plots/streamlines_plane_xy_Z_0_06_zoom.png')
plt.show()


#%% TKE plane XZ Y=0

df = pd.read_csv('B1-1_starccm_turb_plane_xz.csv')

# 1. Préparation des données (Assurez-vous que les noms correspondent à votre dataframe)
# On utilise 'X (m)' pour l'horizontale et 'Z (m)' pour la verticale
x = df['X (m)'].values/H
z = df['Z (m)'].values/H
tke = df['Turbulent Kinetic Energy (J/kg)'].values/(Uref_sim**2)

# 2. Création d'une grille régulière pour l'interpolation
# Augmentez 'res' pour une image plus lisse (ex: 300)
res = 200
xi = np.linspace(x.min(), x.max(), res)
zi = np.linspace(z.min(), z.max(), res)
X_grid, Z_grid = np.meshgrid(xi, zi)

# 3. Interpolation des valeurs de TKE sur la grille XZ
# 'cubic' donne un aspect plus fluide et "physique" proche de vos images
TKE_grid = griddata((x, z), tke, (X_grid, Z_grid), method='cubic')

# 4. Création du graphique
plt.figure(figsize=(15*0.75, 5*0.75))

# Affichage de la carte de chaleur
# cmap='RdYlBu_r' ou 'jet' correspondent souvent aux échelles CFD

levels = np.linspace(tke.min()-0.001, tke.max(), 20)
heatmap = plt.contourf(X_grid, Z_grid, TKE_grid, levels=levels, cmap='turbo')

# Ajout de la barre d'échelle
cbar = plt.colorbar(heatmap)
cbar.set_label('$TKE/U_{ref}^2$', rotation=270, labelpad=15)

ax = plt.gca()

# 3. Add each rectangle to the plot
buildings_xz = [
    [-6.8, 0, 0.8, 1.0], 
    [-5.2, 0, 0.8, 1.0],
    [-3.6, 0, 0.8, 1.0],
    [-2.0, 0, 0.8, 1.0],
    [ -0.4, 0, 0.8, 1.0],
    [ 1.2, 0, 0.8, 1.0],
    [ 2.8, 0, 0.8, 1.0]
]
for b in buildings_xz:
    rect = patches.Rectangle((b[0], b[1]), b[2], b[3], 
                             linewidth=1, 
                             edgecolor='grey', 
                             facecolor='lightgrey', 
                             zorder=5) # zorder=5 ensures they sit ON TOP of streamlines
    ax.add_patch(rect)

# Mise en forme des axes
plt.xlabel('X (x/H)')
plt.ylabel('Z (z/H)')
plt.title('Adim. TKE (Plane XZ Y=0)')

# Optionnel : Masquer les valeurs aberrantes (NaN) dues à l'interpolation
plt.xlim(-10, 12)
plt.ylim(0, 2.1) # On commence souvent à Z=0 pour le sol


plt.tight_layout()

plt.savefig('plots/tke_plane_xz_Y_0.png')
plt.show()


#%% TKE plane XY Z=0.5

df = pd.read_csv('B1-1_starccm_turb_plane_Z0_5.csv')

# 1. Préparation des données (Assurez-vous que les noms correspondent à votre dataframe)
# On utilise 'X (m)' pour l'horizontale et 'Z (m)' pour la verticale
x = df['X (m)'].values/H
z = df['Y (m)'].values/H
tke = df['Turbulent Kinetic Energy (J/kg)'].values/(Uref_sim**2)

# 2. Création d'une grille régulière pour l'interpolation
# Augmentez 'res' pour une image plus lisse (ex: 300)
res = 200
xi = np.linspace(x.min(), x.max(), res)
zi = np.linspace(z.min(), z.max(), res)
X_grid, Z_grid = np.meshgrid(xi, zi)

# 3. Interpolation des valeurs de TKE sur la grille XZ
# 'cubic' donne un aspect plus fluide et "physique" proche de vos images
TKE_grid = griddata((x, z), tke, (X_grid, Z_grid), method='cubic')

# 4. Création du graphique
plt.figure(figsize=(15*0.75, 5*0.75))

# Affichage de la carte de chaleur
# cmap='RdYlBu_r' ou 'jet' correspondent souvent aux échelles CFD

levels = np.linspace(tke.min()-0.001, tke.max(), 20)
heatmap = plt.contourf(X_grid, Z_grid, TKE_grid, levels=levels, cmap='turbo')

# Ajout de la barre d'échelle
cbar = plt.colorbar(heatmap)
cbar.set_label('$TKE/U_{ref}^2$', rotation=270, labelpad=15)

ax = plt.gca()

# 3. Add each rectangle to the plot
x_centers = np.array([-6.4,	-4.8,	-3.2,	-1.6,	0,	1.6, 3.2])
y_centers = [-2, 0, 2]
b_width, b_height = 0.8, 1.2

for yc in y_centers:
    for xc in x_centers:
        rect = patches.Rectangle((xc - b_width/2, yc - b_height/2), 
                                 b_width, b_height, 
                                 facecolor='lightgrey', edgecolor='grey', zorder=5)
        ax.add_patch(rect)

# Mise en forme des axes
plt.xlabel('X (x/H)')
plt.ylabel('Y (y/H)')
plt.title('Adim. TKE (Plane XY Z=0.5)')

# Optionnel : Masquer les valeurs aberrantes (NaN) dues à l'interpolation
plt.xlim(-10, 12)
plt.ylim(-5, 5) # On commence souvent à Z=0 pour le sol

plt.tight_layout()
plt.savefig('plots/tke_plane_xy_Z_0_5.png')
plt.show()

#%% Residuals

file = 'B1-1_starccm_residuals.csv'
df = pd.read_csv(file)

df.columns = df.columns.str.replace(": Residual", "", regex=False)


fig, ax=plt.subplots(figsize=(15*0.75,5*0.75))
df.plot(x='Iteration',ax=ax)
# ax=plt.gca()
ax.set_yscale('log')
ax.set_ylim(10E-11,None)
ax.set_xlim(0,1500)
ax.set_title('Residuals')
ax.legend()
plt.show()

#%% Wall y+

########## along X #########

file = 'B1-1_starccm_wall_y+.csv'
df = pd.read_csv(file)


fig, ax = plt.subplots(figsize=(12*0.5,8*0.5))
ax.hlines(y=30,xmin=-12,xmax=12,color='r',linestyle='--',alpha=0.5)
for i in range(1,8,1):
    col=f'Horizontal Probe obstacle{i}'
    ax.plot(df[col+': Position[X] (m)']/H,df[col+': Wall Y+'],
            marker='+',linestyle='',
            # markersize=10,
            label = f'Obstacle {i}')
col='Horizontal Probe z=0,y=H'
ax.plot(df[col+': Position[X] (m)']/H,df[col+': Wall Y+'],
            marker='+',linestyle='',
            # markersize=10,
            label = 'Street')

ax.set_xlim(-12,12)
ax.set_xlabel('X (x/H)')
ax.set_ylabel('$y^+$')
ax.set_title('Wall $y^+$')
ax.legend()

ax.grid()

plt.show()

############ along Y ###########"

file = 'B1-1_starccm_wall_y+_along_y.csv'
df = pd.read_csv(file)


fig, ax = plt.subplots(figsize=(12*0.5,8*0.5))
ax.hlines(y=30,xmin=-12,xmax=12,color='r',linestyle='--',alpha=0.5)

probe_X=np.array([-4,-2.4,-0.8,0.8])
col='Horizontal Probe X=-4;Z=0'
ax.plot(df[col+': Position[Y] (m)']/H,df[col+': Wall Y+'],
        marker='+',linestyle='',
        # markersize=12,
        label = 'X=-4')
for x in probe_X[1:]:
    col=f'Horizontal Probe X={x};Z=0'
    ax.plot(df[col+': Position[Y] (m)']/H,df[col+': Wall Y+'],
            marker='+',linestyle='',
            # markersize=12,
            label = f'X={x}')
    
ax.set_xlim(-4,4)
ax.set_xlabel('Y (x/H)')
ax.set_ylabel('$y^+$')
ax.set_title('Wall $y^+$')
ax.legend()

ax.grid()

plt.show()


#%% plot y+ probes

fig,ax=plt.subplots(figsize=(12*0.5,8*0.5))

tab10=['tab:blue','tab:orange','tab:green','tab:red','tab:purple','tab:brown','tab:pink','tab:gray','tab:olive','tab:cyan']

file = 'B1-1_starccm_wall_y+_along_y.csv'
df = pd.read_csv(file)



#ax.hlines(y=30,xmin=-12,xmax=12,color='r',linestyle='--',alpha=0.5)

probe_X=np.array([-4,-2.4,-0.8,0.8])
col='Horizontal Probe X=-4;Z=0'
ax.plot([-4]*len(df[col+': Position[Y] (m)']),df[col+': Position[Y] (m)']/H,
        #marker='+',
        linestyle='--',
        # markersize=12,
        label = 'X=-4')
for x in probe_X[1:]:
    col=f'Horizontal Probe X={x};Z=0'
    ax.plot([x]*len(df[col+': Position[Y] (m)']),df[col+': Position[Y] (m)']/H,
            #marker='+',
            linestyle='--',
            # markersize=12,
            label = f'X={x}')
    
file = 'B1-1_starccm_wall_y+.csv'
df = pd.read_csv(file)


#ax.hlines(y=30,xmin=-12,xmax=12,color='r',linestyle='--',alpha=0.5)
for i in range(1,8,1):
    col=f'Horizontal Probe obstacle{i}'
    ax.plot(df[col+': Position[X] (m)']/H,[0]*len(df[col+': Position[X] (m)']),
            # marker='+',
            linestyle='-',color=tab10[i-1],
            # markersize=10,
            label = f'Obstacle {i}')
col='Horizontal Probe z=0,y=H'
ax.plot(df[col+': Position[X] (m)']/H,[1]*len(df[col+': Position[X] (m)']),
            # marker='+',
            linestyle='-',color='tab:grey',
            # markersize=10,
            label = 'Street')

x_centers = np.array([-6.4,	-4.8,	-3.2,	-1.6,	0,	1.6, 3.2])
y_centers = [-2, 0, 2]
b_width, b_height = 0.8, 1.2

for yc in y_centers:
    for xc in x_centers:
        rect = patches.Rectangle((xc - b_width/2, yc - b_height/2), 
                                 b_width, b_height, 
                                 facecolor='lightgrey', edgecolor='grey', zorder=0)
        ax.add_patch(rect)
        
ax.legend()

ax.set_xlim(-10,10)
ax.set_ylim(-4,4)
ax.set_title('Wall $y^+$ probes')

#%%

fig,ax=plt.subplots(figsize=(12*0.5,8*0.5))

tab10=['tab:blue','tab:orange','tab:green','tab:red','tab:purple','tab:brown','tab:pink','tab:gray','tab:olive','tab:cyan']


probe_X=[0.56,0.8,1.04]
probe_Y=[0,-1]
# Wind profile
for y in probe_Y:
    for x in probe_X:
        ax.scatter(x,y,color='k',marker='o')

#ax.hlines(y=30,xmin=-12,xmax=12,color='r',linestyle='--',alpha=0.5)



x_centers = np.array([-6.4,	-4.8,	-3.2,	-1.6,	0,	1.6, 3.2])
y_centers = [-2, 0, 2]
b_width, b_height = 0.8, 1.2

for yc in y_centers:
    for xc in x_centers:
        if (xc,yc)==(0,0):
            rect = patches.Rectangle((xc - b_width/2, yc - b_height/2), 
                                     b_width, b_height, 
                                     facecolor='grey', edgecolor='grey', zorder=0)
        else:
            rect = patches.Rectangle((xc - b_width/2, yc - b_height/2), 
                                 b_width, b_height, 
                                 facecolor='lightgrey', edgecolor='grey', zorder=0)
        ax.add_patch(rect)
        
ax.legend()

ax.set_xlim(-7.5,4)
ax.set_ylim(-3,3)
ax.set_title('Vertical probes')

#%%

fig,ax=plt.subplots(figsize=(8*0.5,8*0.5))

tab10=['tab:blue','tab:orange','tab:green','tab:red','tab:purple','tab:brown','tab:pink','tab:gray','tab:olive','tab:cyan']

probe_X=[0.52,0.60,0.76,0.92,1.08,1.16]
yy=[0,-4]

for x in probe_X:
    ax.plot([x,x],yy,color='orange',linestyle='--')


probe_X=[1.20,1.28,1.36,1.44]
yy=[-0.6,-1.4]
for x in probe_X:
    ax.plot([x,x],yy,color='r',linestyle='-')


#ax.hlines(y=30,xmin=-12,xmax=12,color='r',linestyle='--',alpha=0.5)



x_centers = np.array([-6.4,	-4.8,	-3.2,	-1.6,	0,	1.6, 3.2])
y_centers = [-2, 0, 2]
b_width, b_height = 0.8, 1.2

for yc in y_centers:
    for xc in x_centers:
        if (xc,yc)==(0,0):
            rect = patches.Rectangle((xc - b_width/2, yc - b_height/2), 
                                     b_width, b_height, 
                                     facecolor='grey', edgecolor='grey', zorder=0)
        else:
            rect = patches.Rectangle((xc - b_width/2, yc - b_height/2), 
                                 b_width, b_height, 
                                 facecolor='lightgrey', edgecolor='grey', zorder=0)
        ax.add_patch(rect)
        
ax.legend()

ax.set_xlim(-2,2)
ax.set_ylim(-2,2)
ax.set_title('Horizontal K probes')


