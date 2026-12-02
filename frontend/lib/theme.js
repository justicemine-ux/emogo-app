import { StyleSheet } from 'react-native';
export const colors = { ink:'#23342F', mint:'#DDF4E8', dark:'#236B50', muted:'#697D73', bg:'#F6F8F4', line:'#DDE8DF', white:'#FFFFFF', amber:'#F6ECD2', red:'#A94546' };
export const styles = StyleSheet.create({
  screen:{ flex:1,backgroundColor:colors.bg },content:{ padding:24,paddingTop:28,paddingBottom:45 },
  eyebrow:{fontSize:12,letterSpacing:2,fontWeight:'800',color:colors.dark,marginBottom:10},
  title:{fontSize:32,fontWeight:'800',letterSpacing:-1.2,color:colors.ink,lineHeight:39},
  subtitle:{fontSize:15,color:colors.muted,lineHeight:23,marginTop:10,marginBottom:22},
  card:{backgroundColor:'#FFFFFF',padding:20,borderRadius:20,borderWidth:1,borderColor:colors.line,marginBottom:16},
  cardTitle:{fontSize:18,color:colors.ink,fontWeight:'800',marginBottom:9},
  label:{fontSize:13,color:colors.muted,fontWeight:'700',marginBottom:8},
  input:{minHeight:49,backgroundColor:'#F5F8F5',borderRadius:11,padding:13,color:colors.ink,borderWidth:1,borderColor:colors.line,marginBottom:16},
  button:{backgroundColor:colors.dark,borderRadius:14,paddingVertical:15,paddingHorizontal:18,alignItems:'center',justifyContent:'center',marginTop:4},
  buttonSecondary:{backgroundColor:colors.mint,borderRadius:14,paddingVertical:13,paddingHorizontal:16,alignItems:'center',justifyContent:'center',marginTop:8},
  buttonText:{color:'#FFFFFF',fontWeight:'800',fontSize:15},
  secondaryText:{color:colors.dark,fontWeight:'800',fontSize:15},
  note:{fontSize:12,color:colors.muted,lineHeight:19,marginTop:12},
  success:{backgroundColor:'#E5F5E9',padding:13,borderRadius:12,color:'#286C4D',marginTop:13},
  error:{backgroundColor:'#FCE9E7',padding:13,borderRadius:12,color:'#9B3332',marginTop:13},
});
