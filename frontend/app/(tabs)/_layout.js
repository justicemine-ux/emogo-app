import { Tabs } from 'expo-router';
import { Text } from 'react-native';
const icon=(emoji)=>({color})=><Text style={{fontSize:21,color}}>{emoji}</Text>;
export default function Layout(){return <Tabs screenOptions={{headerShown:false,tabBarActiveTintColor:'#246F51',tabBarInactiveTintColor:'#93A39A',tabBarStyle:{backgroundColor:'#fff',height:68,paddingTop:7,paddingBottom:8,borderTopColor:'#E5EEE6'},tabBarLabelStyle:{fontWeight:'700',fontSize:11}}}>
 <Tabs.Screen name="index" options={{title:'Home',tabBarIcon:icon('⌂')}}/>
 <Tabs.Screen name="mood" options={{title:'Mood',tabBarIcon:icon('☺')}}/>
 <Tabs.Screen name="vlog" options={{title:'Vlog',tabBarIcon:icon('▣')}}/>
 <Tabs.Screen name="gps" options={{title:'GPS',tabBarIcon:icon('⌖')}}/>
 </Tabs>}
