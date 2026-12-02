import React,{useState,useEffect} from 'react';
import {View,Text,ScrollView,TouchableOpacity,Linking} from 'react-native';
import {useRouter} from 'expo-router';
import * as Notifications from 'expo-notifications';
import {request,apiUrl} from '../../lib/api';
import {styles,colors} from '../../lib/theme';
export default function Home(){
 const nav=useRouter(); const [stats,setStats]=useState(null); const [error,setError]=useState(''); const [busy,setBusy]=useState(false); const [reminder,setReminder]=useState('');
 async function reload(){try{setStats(await request('/api/stats'));setError('')}catch(e){setError(e.message)}}
 useEffect(()=>{reload()},[]);
 async function reminders(){setBusy(true);try{
  const perm=await Notifications.requestPermissionsAsync(); if(!perm.granted){setReminder('Notifications permission denied.');return;}
  await Notifications.cancelAllScheduledNotificationsAsync();
  for(const hour of [9,14,20]) await Notifications.scheduleNotificationAsync({content:{title:'EmoGo check-in',body:'Record your mood, 1-second vlog and GPS.'},trigger:{type:Notifications.SchedulableTriggerInputTypes.DAILY,hour,minute:0}});
  setReminder('Daily reminders enabled at 09:00, 14:00 and 20:00.');
 }catch(e){setReminder(e.message)}finally{setBusy(false)}}
 return <ScrollView style={styles.screen} contentContainerStyle={styles.content}>
  <Text style={styles.eyebrow}>EXPERIENCE SAMPLING</Text><Text style={styles.title}>How are you,\nright now?</Text>
  <Text style={styles.subtitle}>A mindful 1-minute check-in. Capture how you feel, a tiny vlog, and where you are — only when you choose to share.</Text>
  <View style={[styles.card,{backgroundColor:'#DFF3E7',borderColor:'#DFF3E7'}]}><Text style={{fontSize:14,color:colors.dark,fontWeight:'800'}}>TODAY'S CHECK-IN</Text><Text style={{fontSize:23,fontWeight:'800',color:colors.ink,marginTop:10}}>Three moments. One story.</Text><Text style={{color:colors.muted,marginTop:8,lineHeight:20}}>Try morning, afternoon and evening check-ins. Coursework requires 3+ records in each stream over more than 12 hours.</Text></View>
  <Text style={[styles.cardTitle,{marginTop:10}]}>Capture a moment</Text>
  {[["☺",'Mood check-in','Rate your current feelings','/(tabs)/mood'],['▣','One-second vlog','Capture a quick visual moment','/(tabs)/vlog'],['⌖','GPS check-in','Share an optional location','/(tabs)/gps']].map(([emoji,title,desc,dest])=><TouchableOpacity key={title} onPress={()=>nav.push(dest)} style={[styles.card,{flexDirection:'row',alignItems:'center'}]}><Text style={{fontSize:32,width:54,color:colors.dark}}>{emoji}</Text><View style={{flex:1}}><Text style={{fontWeight:'800',fontSize:17,color:colors.ink}}>{title}</Text><Text style={{marginTop:3,color:colors.muted,fontSize:12}}>{desc}</Text></View><Text style={{fontSize:20,color:colors.dark}}>›</Text></TouchableOpacity>)}
  <View style={styles.card}><Text style={styles.cardTitle}>Collection progress</Text>{stats?Object.entries(stats.types).map(([kind,v])=><View key={kind} style={{flexDirection:'row',justifyContent:'space-between',marginTop:10}}><Text style={{color:colors.muted,textTransform:'capitalize'}}>{kind}</Text><Text style={{fontWeight:'800',color:v.requirement_met?colors.dark:colors.ink}}>{v.count} records · {v.span_hours}h {v.requirement_met?'✓':''}</Text></View>):<Text style={styles.note}>Open the app with a working backend to view progress.</Text>}{!!error&&<Text style={styles.error}>{error}</Text>}<TouchableOpacity style={styles.buttonSecondary} onPress={reload}><Text style={styles.secondaryText}>Refresh progress</Text></TouchableOpacity></View>
  <TouchableOpacity style={styles.buttonSecondary} disabled={busy} onPress={reminders}><Text style={styles.secondaryText}>Enable 3 daily check-in reminders</Text></TouchableOpacity>{!!reminder&&<Text style={styles.note}>{reminder}</Text>}
  <TouchableOpacity style={styles.buttonSecondary} onPress={()=>{try{Linking.openURL(apiUrl('/export'))}catch(e){setError(e.message)}}}><Text style={styles.secondaryText}>Open public data export ↗</Text></TouchableOpacity>
  <Text style={styles.note}>Privacy: classroom public export includes uploaded videos and exact GPS values. Use only consented demonstration content and avoid personally identifying locations.</Text>
 </ScrollView>
}
