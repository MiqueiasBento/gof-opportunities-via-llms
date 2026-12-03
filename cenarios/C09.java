import java.util.ArrayList;
import java.util.List;

public class C09 {
    interface Sessao {
        void enviar(String mensagem);
        List<String> finalizar();
    }
    static final class SessaoLocal implements Sessao {
        private final List<String> linhas = new ArrayList<>();
        public void enviar(String mensagem) {
            linhas.add("LOCAL " + mensagem);
        }
        public List<String> finalizar() {
            return List.copyOf(linhas);
        }
    }
    static final class SessaoRemota implements Sessao {
        private final String endereco;
        private final List<String> fila = new ArrayList<>();
        SessaoRemota(String endereco) {
            this.endereco = endereco;
        }
        public void enviar(String mensagem) {
            fila.add(endereco + " <- " + mensagem);
        }
        public List<String> finalizar() {
            return List.copyOf(fila);
        }
    }
    static abstract class Sincronizacao {
        final List<String> executar(List<String> registros) {
            Sessao sessao;
            if (this instanceof SincronizacaoLocal) {
                sessao = new SessaoLocal();
            } else if (this instanceof SincronizacaoRemota) {
                sessao = new SessaoRemota(((SincronizacaoRemota) this).endereco);
            } else throw new IllegalStateException("Canal desconhecido");
            int sequencia = 0;
            for (String registro : registros) {
                if (!registro.isBlank()) sessao.enviar(++sequencia + ":" + registro);
            }
            return sessao.finalizar();
        }
    }
    static final class SincronizacaoLocal extends Sincronizacao { }
    static final class SincronizacaoRemota extends Sincronizacao {
        final String endereco;
        SincronizacaoRemota(String endereco) {
            this.endereco = endereco;
        }
    }
    public static void main(String[] args) {
        List<String> dados = List.of("Ana", "", "Bia");
        System.out.println(new SincronizacaoLocal().executar(dados));
        System.out.println(new SincronizacaoRemota("fila-campus").executar(dados));
    }
}
