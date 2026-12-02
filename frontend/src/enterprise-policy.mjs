export const enterpriseTabs = access => access?.enterprise ? ['Overview','Permissions',...(access.manage_users?['Users','Audit']:[])] : [];
