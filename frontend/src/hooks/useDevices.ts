import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { deviceApi, specApi, type DeviceCreate, type PropertySet, type ActionCall } from '../api/devices'
import { useDeviceStore } from '../stores/deviceStore'
import { useEffect } from 'react'

export function useDevices() {
  const setDevices = useDeviceStore((s) => s.setDevices)

  const query = useQuery({
    queryKey: ['devices'],
    queryFn: deviceApi.list,
    refetchInterval: 30000,
  })

  useEffect(() => {
    if (query.data) {
      setDevices(query.data)
    }
  }, [query.data, setDevices])

  return query
}

export function useAddDevice() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (data: DeviceCreate) => deviceApi.create(data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['devices'] }),
  })
}

export function useDeleteDevice() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => deviceApi.delete(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['devices'] }),
  })
}

export function useDeviceSpec(model: string | undefined) {
  return useQuery({
    queryKey: ['spec', model],
    queryFn: () => specApi.get(model!),
    enabled: !!model,
    staleTime: 5 * 60_000,
    retry: false,
  })
}

export function useSetProperty(deviceId: string) {
  return useMutation({
    mutationFn: (data: PropertySet) => deviceApi.setProperty(deviceId, data),
  })
}

export function useCallAction(deviceId: string) {
  return useMutation({
    mutationFn: (data: ActionCall) => deviceApi.callAction(deviceId, data),
  })
}
